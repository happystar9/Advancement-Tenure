import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import packet_decision_handlers as president
from app.handlers.table import packet_decision_handlers as provost
from app.handlers.table import packet_decision_handlers as provost_recommend
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import rows, updated

SENT = {"at_forward": True, "at_changed_at": "2026-10-20T00:00:00+00:00", "review_type": "interim"}
CHOSEN_AT = "2026-11-01T00:00:00+00:00"


def provost_not_recommend():
    return asyncio.run(provost.handle_patch_provost_decision(RequestView(params={"reviewId": "7"})))


def provost_recommends():
    return asyncio.run(provost_recommend.handle_patch_provost_forward(RequestView(params={"reviewId": "7"})))


def president_decides(approved):
    req = RequestView(params={"reviewId": "7"}, body={"approved": approved})

    return asyncio.run(president.handle_patch_president_decision(req))


def test_provost_not_recommend_leaves_the_president_to_choose(act_as, packet_db):
    act_as("provost")
    db = packet_db(provost, rows({**SENT, "provost_forward": True, "provost_changed_at": None}), updated())

    result = provost_not_recommend()

    assert result == {"status": 200, "json": {"approved": False}}
    sql = db.query.await_args_list[1].args[0]
    assert "provost_forward = FALSE" in sql
    assert "pres_approve = CASE WHEN pres_changed_at IS NULL THEN NULL" in sql


def test_provost_can_switch_a_recorded_recommend_to_not_recommend(act_as, packet_db):
    act_as("provost")
    db = packet_db(provost, rows({**SENT, "provost_forward": True, "provost_changed_at": CHOSEN_AT}), updated())

    result = provost_not_recommend()

    assert result == {"status": 200, "json": {"approved": False}}
    db.record_audit.assert_awaited_once()


def test_provost_switching_back_restores_the_president_default(act_as, packet_db):
    act_as("provost")
    db = packet_db(
        provost_recommend,
        rows({**SENT, "provost_forward": False, "provost_changed_at": CHOSEN_AT}),
        updated(),
    )

    result = provost_recommends()

    assert result == {"status": 200, "json": {"sent": True}}
    sql = db.query.await_args_list[1].args[0]
    assert "provost_forward = TRUE" in sql
    assert "pres_approve = CASE WHEN pres_changed_at IS NULL AND at_recommend THEN TRUE" in sql


def test_provost_recommend_tells_the_president_they_still_need_to_choose(act_as, packet_db, monkeypatch):
    act_as("provost")
    packet_db(provost_recommend, rows({**SENT, "provost_forward": None, "provost_changed_at": None}), updated())
    notify = AsyncMock()
    monkeypatch.setattr(provost_recommend, "notify_provost_recommended", notify)

    result = provost_recommends()

    assert result == {"status": 200, "json": {"sent": True}}
    notify.assert_awaited_once_with(7)


def test_provost_recommend_on_the_default_changes_nothing(act_as, packet_db):
    act_as("provost")
    db = packet_db(provost_recommend, rows({**SENT, "provost_forward": True, "provost_changed_at": None}))

    result = provost_recommends()

    assert result == {"status": 200, "json": {"sent": True}}
    assert db.query.await_count == 1
    db.record_audit.assert_not_awaited()


def test_president_can_mark_not_recommend_over_the_default(act_as, packet_db):
    act_as("president")
    db = packet_db(president, rows({**SENT, "pres_approve": True, "pres_changed_at": None}), updated())

    result = president_decides(False)

    assert result == {"status": 200, "json": {"approved": False}}
    assert db.query.await_args_list[1].args[1][1] is False


def test_president_chooses_after_the_provost_does_not_recommend(act_as, packet_db):
    act_as("president")
    packet_db(president, rows({**SENT, "pres_approve": None, "pres_changed_at": None}), updated())

    result = president_decides(True)

    assert result == {"status": 200, "json": {"approved": True}}


def test_president_waiting_on_a_choice_can_record_not_recommend(act_as, packet_db):
    act_as("president")
    db = packet_db(president, rows({**SENT, "pres_approve": None, "pres_changed_at": None}), updated())

    result = president_decides(False)

    assert result == {"status": 200, "json": {"approved": False}}
    assert db.query.await_count == 2


def test_president_can_switch_a_recorded_recommend_while_the_board_decides(act_as, packet_db):
    act_as("president")
    current = {**SENT, "review_type": "tenure", "pres_approve": True, "pres_changed_at": CHOSEN_AT}
    db = packet_db(president, rows(current), updated())

    result = president_decides(False)

    assert result == {"status": 200, "json": {"approved": False}}
    db.record_audit.assert_awaited_once()


def test_president_repeating_the_standing_choice_changes_nothing(act_as, packet_db):
    act_as("president")
    db = packet_db(president, rows({**SENT, "pres_approve": True, "pres_changed_at": None}))

    result = president_decides(True)

    assert result == {"status": 200, "json": {"approved": True}}
    assert db.query.await_count == 1


def test_president_waits_for_a_and_t_to_send_the_packet(act_as, packet_db):
    act_as("president")
    packet_db(president, rows({"at_forward": False, "pres_approve": None, "pres_changed_at": None}))

    with pytest.raises(HttpError) as error:
        president_decides(False)

    assert error.value.status_code == 409
