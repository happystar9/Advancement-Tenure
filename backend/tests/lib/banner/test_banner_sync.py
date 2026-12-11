import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError

from app.lib.banner import banner_sync

PERSON = {"banner_id": "@1", "department": "Math", "department_code": "MATH", "division": "Science"}


@pytest.fixture
def fakes(monkeypatch):
    found = {
        "faculty": AsyncMock(return_value=[{"id": 1}]),
        "courses": AsyncMock(return_value=[{"crn": "1"}]),
        "terms": AsyncMock(return_value=[]),
        "start_run": AsyncMock(return_value=7),
        "finish_run": AsyncMock(),
        "replace_courses": AsyncMock(return_value=1),
        "stage": AsyncMock(return_value={"newConflicts": 0, "openConflicts": 0}),
    }

    async def with_transaction(callback):
        return await callback(object())

    monkeypatch.setattr(banner_sync, "fetch_banner_faculty", found["faculty"])
    monkeypatch.setattr(banner_sync, "fetch_banner_courses", found["courses"])
    monkeypatch.setattr(banner_sync, "fetch_banner_terms", found["terms"])
    monkeypatch.setattr(banner_sync, "start_sync_run", found["start_run"])
    monkeypatch.setattr(banner_sync, "finish_sync_run", found["finish_run"])
    monkeypatch.setattr(banner_sync, "replace_banner_courses", found["replace_courses"])
    monkeypatch.setattr(banner_sync, "find_department_divisions", AsyncMock(return_value={}))
    monkeypatch.setattr(banner_sync, "people_to_sync", lambda rows, _divisions: ([PERSON] if rows else [], {}))
    monkeypatch.setattr(banner_sync, "stage_people", found["stage"])
    monkeypatch.setattr(banner_sync, "with_transaction", with_transaction)
    monkeypatch.setattr(banner_sync, "save_academic_terms", AsyncMock(return_value=0))
    monkeypatch.setattr(banner_sync, "course_rows", lambda rows, _ids: rows)

    return found


def _finished_run(fakes):
    run_id, outcome = fakes["finish_run"].await_args.args

    assert run_id == 7

    return outcome


def test_a_pull_replaces_courses_and_is_recorded(fakes):
    result = asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    assert result["coursesSaved"] == 1
    assert result["isCoursesKept"] is False
    assert _finished_run(fakes)["status"] == "succeeded"
    assert _finished_run(fakes)["faculty_pulled"] == 1


def test_no_course_sections_from_banner_keeps_the_saved_courses(fakes):
    fakes["courses"].return_value = []

    result = asyncio.run(banner_sync.pull_banner(banner_sync.MANUAL))

    assert result["isCoursesKept"] is True
    fakes["replace_courses"].assert_not_awaited()


def test_no_faculty_from_banner_keeps_the_saved_courses(fakes):
    fakes["faculty"].return_value = []

    result = asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    assert result["isCoursesKept"] is True
    fakes["replace_courses"].assert_not_awaited()


def test_banner_is_not_queried_when_the_run_cannot_be_recorded(fakes):
    fakes["start_run"].side_effect = RuntimeError("Postgres is down")

    with pytest.raises(RuntimeError):
        asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    fakes["faculty"].assert_not_awaited()
    fakes["courses"].assert_not_awaited()


def test_the_run_is_recorded_before_banner_is_queried(fakes):
    fakes["faculty"].side_effect = lambda: fakes["start_run"].assert_awaited_once_with("scheduled") or [{"id": 1}]

    asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))


def test_a_failed_pull_is_recorded_and_raised(fakes):
    fakes["faculty"].side_effect = RuntimeError("Banner is down")

    with pytest.raises(RuntimeError):
        asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    assert _finished_run(fakes)["status"] == "failed"
    assert _finished_run(fakes)["message"] == banner_sync.PULL_FAILED


def test_a_failed_pull_keeps_our_own_error_message(fakes):
    fakes["faculty"].side_effect = HttpError(502, "Could not read from Banner. Try again later")

    with pytest.raises(HttpError):
        asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    assert _finished_run(fakes)["message"] == "Could not read from Banner. Try again later"


def test_a_banner_failure_saves_nothing(fakes):
    fakes["terms"].side_effect = RuntimeError("Banner dropped the connection")

    with pytest.raises(RuntimeError):
        asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))

    fakes["stage"].assert_not_awaited()
    fakes["replace_courses"].assert_not_awaited()
    assert _finished_run(fakes)["status"] == "failed"


def test_a_failure_recording_the_run_keeps_the_original_error(fakes):
    fakes["faculty"].side_effect = RuntimeError("Banner is down")
    fakes["finish_run"].side_effect = RuntimeError("Postgres is down")

    with pytest.raises(RuntimeError, match="Banner is down"):
        asyncio.run(banner_sync.pull_banner(banner_sync.SCHEDULED))


def test_a_pull_passes_every_pulled_banner_id_so_skipped_people_have_not_departed(fakes):
    fakes["faculty"].return_value = [{"BANNER_ID": "@1"}, {"BANNER_ID": " @2 "}, {"BANNER_ID": None}]

    asyncio.run(banner_sync.pull_banner(banner_sync.MANUAL))

    assert fakes["stage"].await_args.args[2] == {"@1", "@2"}


def test_the_summary_says_when_courses_were_kept():
    result = {"pulled": 0, "newConflicts": 0, "openConflicts": 0, "skippedTotal": 0,
              "termsSaved": 0, "coursesSaved": 0, "isCoursesKept": True}

    assert banner_sync.sync_summary(result).endswith("course sections kept, Banner returned none")
