import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import packet_decision_handlers as handlers
from app.handlers.table import packet_decision_lock
from app.repositories.table.board_review_close import CLOSE_AWAITING_BOARD_SQL
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import rows, updated

FORWARDED_AT = "2026-10-20T00:00:00+00:00"
CHOSEN_AT = "2026-11-01T00:00:00+00:00"
INTERIM = {"at_forward": True, "at_changed_at": FORWARDED_AT, "review_type": "interim", "pres_approve": True}
BOARD_BOUND = {**INTERIM, "review_type": "tenure"}
PRESIDENT_DECIDED = {**INTERIM, "pres_approve": False, "pres_changed_at": CHOSEN_AT}
BOARD_DECIDED = {**BOARD_BOUND, "pres_changed_at": CHOSEN_AT, "bot_approve": True, "bot_changed_at": CHOSEN_AT}
PRESIDENT_DENIED_BOARD_BOUND = {**BOARD_BOUND, "pres_approve": False, "pres_changed_at": CHOSEN_AT}
ENDED_EARLY = {**BOARD_BOUND, "ended_early_at": CHOSEN_AT}
FINAL_REVIEWS = [PRESIDENT_DECIDED, BOARD_DECIDED, PRESIDENT_DENIED_BOARD_BOUND, ENDED_EARLY]


def run(handler, body=None):
    return asyncio.run(handler(RequestView(params={"reviewId": "7"}, body=body or {})))


def provost_not_recommend():
    return run(handlers.handle_patch_provost_decision)


def provost_recommends():
    return run(handlers.handle_patch_provost_forward)


def president_decides(approved):
    return run(handlers.handle_patch_president_decision, {"approved": approved})


def assert_locked(change):
    with pytest.raises(HttpError) as error:
        change()

    assert error.value.status_code == 409
    assert str(error.value) == packet_decision_lock.FINAL_REVIEW_MESSAGE


def update_sql(db):
    return db.query.await_args_list[1].args[0]


def test_president_can_change_an_interim_default_during_the_grace_period(act_as, packet_db):
    act_as("president")
    db = packet_db(handlers, rows(INTERIM), updated())

    assert president_decides(False) == {"status": 200, "json": {"approved": False}}
    assert "pres_changed_at IS NOT DISTINCT FROM $4" in update_sql(db)
    assert db.query.await_args_list[1].args[1][3] is None


def test_provost_can_change_before_the_review_is_final(act_as, packet_db):
    act_as("provost")
    db = packet_db(handlers, rows({**BOARD_BOUND, "provost_forward": True}), updated())

    assert provost_not_recommend() == {"status": 200, "json": {"approved": False}}
    assert "bot_changed_at IS NULL" in update_sql(db)


@pytest.mark.parametrize("current", FINAL_REVIEWS)
def test_president_cannot_change_a_final_review(act_as, packet_db, current):
    act_as("president")
    db = packet_db(handlers, rows(current))

    assert_locked(lambda: president_decides(not current["pres_approve"]))
    assert db.query.await_count == 1
    db.record_audit.assert_not_awaited()


@pytest.mark.parametrize("current", FINAL_REVIEWS)
def test_provost_cannot_change_a_final_review(act_as, packet_db, current):
    act_as("provost")
    packet_db(handlers, rows({**current, "provost_forward": True, "provost_changed_at": CHOSEN_AT}))

    assert_locked(provost_not_recommend)


@pytest.mark.parametrize("current", FINAL_REVIEWS)
def test_provost_cannot_switch_back_to_recommend_on_a_final_review(act_as, packet_db, current):
    act_as("provost")
    packet_db(handlers, rows({**current, "provost_forward": False, "provost_changed_at": CHOSEN_AT}))

    assert_locked(provost_recommends)


def test_the_interim_default_locks_once_the_grace_period_ends(act_as, packet_db, monkeypatch):
    act_as("president")
    packet_db(handlers, rows(INTERIM))
    past_semester = [{"starts_on": "2026-08-20", "ends_on": "2026-10-31"}]
    monkeypatch.setattr(packet_decision_lock, "load_academic_semesters", AsyncMock(return_value=past_semester))

    assert_locked(lambda: president_decides(False))


def test_a_change_that_lost_a_race_to_a_final_decision_is_refused(act_as, packet_db):
    act_as("president")
    packet_db(handlers, rows(BOARD_BOUND), updated(0))

    with pytest.raises(HttpError) as error:
        president_decides(False)

    assert error.value.status_code == 409


def test_the_board_still_closes_a_review_the_president_denied():
    """Locking the Provost and President leaves the Board path as it was."""
    assert "rv.pres_changed_at IS NOT NULL" in CLOSE_AWAITING_BOARD_SQL
    assert "pres_approve IS TRUE OR" in CLOSE_AWAITING_BOARD_SQL
