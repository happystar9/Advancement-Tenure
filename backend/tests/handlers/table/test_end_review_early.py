import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import end_review_early_handler as handler
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import rows, updated

OPEN_REVIEW = {
    "ended_early_at": None, "pres_changed_at": None, "pres_approve": None,
    "at_changed_at": None, "bot_approve": None,
}


@pytest.fixture(autouse=True)
def no_calendar(monkeypatch):
    monkeypatch.setattr(handler, "load_academic_semesters", AsyncMock(return_value=[]))


@pytest.fixture(autouse=True)
def fet_access(monkeypatch):
    access = AsyncMock(return_value=["Thomas Barnes"])
    monkeypatch.setattr(handler, "end_fet_access", access)

    return access


def end(body=None, review_id="7"):
    req = RequestView(params={"reviewId": review_id}, body=body or {})

    return asyncio.run(handler.handle_post_end_review_early(req))


@pytest.mark.parametrize("role_name", ["atc", "provost", "president", "fet_lead"])
def test_only_admin_can_end_a_review(act_as, packet_db, role_name):
    act_as(role_name)
    db = packet_db(handler)

    with pytest.raises(HttpError) as error:
        end()

    assert error.value.status_code == 403
    db.query.assert_not_awaited()


def test_admin_ends_a_review_with_a_reason(act_as, packet_db, fet_access):
    act_as("admin")
    db = packet_db(handler, rows(OPEN_REVIEW), updated())

    result = end({"reason": "  Faculty member resigned  "})

    assert result == {"status": 200, "json": {"endedEarly": True}}
    assert db.query.await_args_list[1].args[1] == [7, 3, "Faculty member resigned"]
    fet_access.assert_awaited_once_with(7)
    audit = db.record_audit.await_args.args[1]
    assert audit["details"]["reason"] == "Faculty member resigned"
    assert audit["details"]["fetAccessEndedFor"] == ["Thomas Barnes"]


def test_the_reason_is_optional(act_as, packet_db):
    act_as("admin")
    db = packet_db(handler, rows(OPEN_REVIEW), updated())

    end({"reason": "   "})

    assert db.query.await_args_list[1].args[1] == [7, 3, None]


def test_a_review_cannot_be_ended_twice(act_as, packet_db):
    act_as("admin")
    db = packet_db(handler, rows({**OPEN_REVIEW, "ended_early_at": "2026-11-19"}))

    with pytest.raises(HttpError) as error:
        end()

    assert error.value.status_code == 409
    db.record_audit.assert_not_awaited()


def test_a_review_with_a_final_decision_cannot_be_ended(act_as, packet_db):
    act_as("admin")
    packet_db(handler, rows({**OPEN_REVIEW, "pres_approve": True, "pres_changed_at": "2026-11-01"}))

    with pytest.raises(HttpError) as error:
        end()

    assert error.value.status_code == 409


def test_a_missing_review_is_not_found(act_as, packet_db):
    act_as("admin")
    packet_db(handler, rows())

    with pytest.raises(HttpError) as error:
        end()

    assert error.value.status_code == 404


def test_a_long_reason_is_refused(act_as, packet_db):
    act_as("admin")
    db = packet_db(handler)

    with pytest.raises(HttpError) as error:
        end({"reason": "x" * 1001})

    assert error.value.status_code == 400
    db.query.assert_not_awaited()


def test_a_warning_comes_back_when_fet_access_could_not_be_ended(act_as, packet_db, fet_access):
    act_as("admin")
    packet_db(handler, rows(OPEN_REVIEW), updated())
    fet_access.return_value = None

    result = end()

    assert "accessWarning" in result["json"]
