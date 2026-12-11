import asyncio
from datetime import date
from unittest.mock import AsyncMock

from app.repositories.banner import banner_course_repository as repository

COURSE = {
    "banner_id": "00012345", "term_code": "202540", "crn": "40123", "term_description": "Fall 2025",
    "start_date": date(2025, 8, 25), "subject_code": "BIOL", "course_number": "1010",
    "section_number": "001", "course_title": "General Biology", "schedule_type": "LEC",
    "section_status": "A", "enrollment": 28, "max_enrollment": 30, "is_primary_instructor": True,
}


def run_replace(monkeypatch, courses):
    client = AsyncMock()

    return asyncio.run(repository.replace_banner_courses(client, courses)), client


def test_a_pull_clears_then_inserts_one_array_per_column(monkeypatch):
    saved, client = run_replace(monkeypatch, [COURSE])

    assert saved == 1
    assert client.query.await_args_list[0].args == (repository.CLEAR_SQL,)

    sql, params = client.query.await_args_list[1].args
    assert sql == repository.INSERT_SQL
    assert params == [[COURSE[name]] for name, _ in repository.COLUMNS]


def test_a_pull_with_no_courses_only_clears(monkeypatch):
    saved, client = run_replace(monkeypatch, [])

    assert saved == 0
    assert client.query.await_count == 1


def test_columns_match_the_stored_row():
    assert [name for name, _ in repository.COLUMNS] == list(COURSE)
