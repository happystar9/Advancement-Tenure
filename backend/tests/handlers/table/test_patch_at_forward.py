import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import packet_decision_handlers as handler
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import rows, updated


@pytest.fixture(autouse=True)
def fet_access(monkeypatch):
    access = AsyncMock(return_value=[
        {"fac_id": 4, "first_name": "Thomas", "last_name": "Barnes"},
        {"fac_id": 6, "first_name": "Jed", "last_name": "Rasmussen"},
    ])
    sync = AsyncMock()
    monkeypatch.setattr(handler, "close_open_team_windows", access)
    monkeypatch.setattr(handler, "sync_review_access", sync)

    return access, sync


@pytest.fixture(autouse=True)
def letter_pdf(monkeypatch):
    refresh = AsyncMock()
    monkeypatch.setattr(handler, "refresh_synopsis_pdf", refresh)

    return refresh


@pytest.fixture(autouse=True)
def provost_share(monkeypatch):
    share = AsyncMock()
    monkeypatch.setattr(handler, "share_review_folder_with_role", share)

    return share


READY = {"fet_forward": True, "at_forward": False, "has_letter": True, "members_agreed": True}


def send(review_id="7", body=None):
    req = RequestView(params={"reviewId": review_id}, body={"recommend": True} if body is None else body)

    return asyncio.run(handler.handle_patch_at_forward(req))


@pytest.mark.parametrize("current", [
    {**READY, "fet_forward": False},
    {**READY, "has_letter": False},
    {**READY, "members_agreed": False},
])
def test_admin_cannot_forward_before_the_fet_packet_is_complete(act_as, packet_db, letter_pdf, current):
    act_as("admin")
    db = packet_db(handler, rows(current))

    with pytest.raises(HttpError) as error:
        send()

    assert error.value.status_code == 409
    assert db.query.await_count == 1
    letter_pdf.assert_not_awaited()
    db.record_audit.assert_not_awaited()


@pytest.mark.parametrize("body", [{}, {"recommend": None}, {"recommend": "yes"}])
def test_admin_must_choose_a_recommendation(act_as, packet_db, body):
    act_as("admin")
    db = packet_db(handler)

    with pytest.raises(HttpError) as error:
        send(body=body)

    assert error.value.status_code == 400
    db.query.assert_not_awaited()


@pytest.mark.parametrize("role_name", ["atc", "provost", "fet_lead"])
def test_only_admin_can_forward(act_as, packet_db, role_name):
    act_as(role_name)
    db = packet_db(handler)

    with pytest.raises(HttpError) as error:
        send()

    assert error.value.status_code == 403
    db.query.assert_not_awaited()


@pytest.mark.parametrize("is_recommended", [True, False])
def test_admin_records_the_a_t_recommendation_while_forwarding(act_as, packet_db, is_recommended):
    act_as("admin")
    db = packet_db(handler, rows(READY), updated())

    result = send(body={"recommend": is_recommended})

    assert result == {"status": 200, "json": {"sent": True}}
    update = db.query.await_args_list[1]
    assert "at_recommend = $2" in update.args[0]
    assert update.args[1] == [7, is_recommended, 3]
    audit = db.record_audit.await_args.args[1]
    assert audit["details"]["to"] == "Provost and President"
    assert audit["details"]["recommend"] is is_recommended


def test_already_forwarded_packet_is_not_sent_twice(act_as, packet_db):
    act_as("admin")
    db = packet_db(handler, rows({**READY, "at_forward": True}))

    result = send()

    assert result == {"status": 200, "json": {"sent": True}}
    assert db.query.await_count == 1
    db.record_audit.assert_not_awaited()


def test_missing_review_is_not_found(act_as, packet_db):
    act_as("admin")
    packet_db(handler, rows())

    with pytest.raises(HttpError) as error:
        send()

    assert error.value.status_code == 404


def test_forwarding_ends_access_for_the_whole_fet(act_as, packet_db, fet_access):
    act_as("admin")
    access, sync = fet_access
    db = packet_db(handler, rows(READY), updated())

    send()

    access.assert_awaited_once_with(7)
    sync.assert_awaited_once_with(7, should_reset_attempts=True)
    details = db.record_audit.await_args.args[1]["details"]
    assert details["fetAccessEndedFor"] == ["Thomas Barnes", "Jed Rasmussen"]


def test_rejected_forward_leaves_fet_access_alone(act_as, packet_db, fet_access):
    act_as("admin")
    access, sync = fet_access
    packet_db(handler, rows({**READY, "fet_forward": False}))

    with pytest.raises(HttpError):
        send()

    access.assert_not_awaited()
    sync.assert_not_awaited()


def test_sharepoint_failure_does_not_undo_the_forward(act_as, packet_db, fet_access):
    act_as("admin")
    _access, sync = fet_access
    sync.side_effect = OSError("Could not reach SharePoint")
    db = packet_db(handler, rows(READY), updated())

    result = send()

    assert result == {"status": 200, "json": {"sent": True}}
    db.record_audit.assert_awaited_once()


def test_failure_to_end_access_still_forwards_and_is_flagged(act_as, packet_db, fet_access):
    act_as("admin")
    access, sync = fet_access
    access.side_effect = RuntimeError("database went away")
    db = packet_db(handler, rows(READY), updated())

    result = send()

    assert result["json"]["sent"] is True
    assert "could not be ended" in result["json"]["accessWarning"]
    sync.assert_not_awaited()
    details = db.record_audit.await_args.args[1]["details"]
    assert details["isFetAccessEndFailed"] is True
    assert details["fetAccessEndedFor"] == []


def test_forwarding_shares_the_review_folder_with_the_provost_and_president(act_as, packet_db, provost_share):
    act_as("admin")
    packet_db(handler, rows(READY), updated())

    send()

    assert [call.args for call in provost_share.await_args_list] == [(7, "provost"), (7, "president")]


def test_forwarding_starts_the_provost_and_president_at_recommend_only_when_at_recommended(act_as, packet_db):
    act_as("admin")
    db = packet_db(handler, rows(READY), updated())

    send(body={"recommend": False})

    sql = " ".join(db.query.await_args_list[1].args[0].split())
    assert "provost_forward = CASE WHEN provost_changed_at IS NOT NULL THEN provost_forward WHEN $2 THEN TRUE END" in sql
    assert "pres_approve = CASE WHEN pres_changed_at IS NOT NULL THEN pres_approve WHEN $2 THEN TRUE END" in sql


def test_rejected_or_repeated_forward_does_not_share_again(act_as, packet_db, provost_share):
    act_as("admin")
    packet_db(handler, rows({**READY, "at_forward": True}))

    send()

    provost_share.assert_not_awaited()


def test_forwarding_saves_the_a_t_letter_pdf_first(act_as, packet_db, letter_pdf):
    act_as("admin")
    packet_db(handler, rows(READY), updated())

    send()

    letter_pdf.assert_awaited_once_with(7)


def test_a_failed_letter_pdf_does_not_send_the_packet(act_as, packet_db, letter_pdf, provost_share):
    act_as("admin")
    letter_pdf.side_effect = OSError("Could not reach SharePoint")
    db = packet_db(handler, rows(READY))

    with pytest.raises(HttpError) as error:
        send()

    assert error.value.status_code == 502
    assert db.query.await_count == 1
    provost_share.assert_not_awaited()
    db.record_audit.assert_not_awaited()
