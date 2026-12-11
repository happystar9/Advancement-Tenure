import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock
from urllib.error import URLError

from app.lib.docs import review_sharepoint_grant as grant
from app.lib.docs.graph_error import GraphError
from app.lib.docs.review_access import group_review_access, sync_review_access
from app.lib.docs.review_sharepoint_grant import (
    SHARE_ATTEMPT_CAP,
    is_rejected_recipient,
    is_temporary,
    stopped_reason,
)


def _graph(status, code):
    return GraphError("Could not share dossier", status=status, code=code)


def _network_error():
    try:
        raise OSError("Could not reach SharePoint") from URLError("down")
    except OSError as error:
        return error


def test_busy_or_unreachable_sharepoint_is_temporary():
    assert is_temporary(_graph(503, "serviceNotAvailable"))
    assert is_temporary(_graph(429, "activityLimitReached"))
    assert is_temporary(_network_error())
    assert is_temporary(TimeoutError())


def test_refused_address_and_denied_app_are_not_temporary():
    assert not is_temporary(_graph(400, "sharingFailed"))
    assert not is_temporary(_graph(403, "accessDenied"))
    assert is_rejected_recipient(_graph(400, "sharingFailed"))
    assert not is_rejected_recipient(_graph(403, "accessDenied"))
    assert "not allowed" in stopped_reason(_graph(403, "accessDenied"))


def test_raise_graph_keeps_status_and_code():
    body = b'{"error": {"code": "sharingFailed", "message": "There was a problem sharing"}}'

    try:
        grant.raise_graph("Could not share dossier", body, 400)
    except GraphError as error:
        assert error.status == 400
        assert error.code == "sharingFailed"


def test_refused_address_does_not_stop_the_rest_of_the_team(monkeypatch):
    invited = []

    def invite(_item_id, email):
        if email == "bad@college.edu":
            raise _graph(400, "sharingFailed")

        invited.append(email)

    monkeypatch.setattr(grant, "ensure_folders", lambda _folder: None)
    monkeypatch.setattr(grant, "_folder_id", lambda _folder: "item-1")
    monkeypatch.setattr(grant, "_list_permissions", lambda _item_id: [])
    monkeypatch.setattr(grant, "_invite", invite)
    result = grant.push_grant(["bad@college.edu", "ada@snow.edu"], "Jane Doe 482913/Dossiers", "jane@snow.edu")

    assert result["rejected"] == ["bad@college.edu"]
    assert invited == ["ada@snow.edu", "jane@snow.edu"]


def _patch_sync(monkeypatch, row, push_grant):
    async def emails(_review_id):
        return ["ada@snow.edu"]

    async def faculty(_review_id):
        return {"faculty_id": 4, "first_name": "Ada", "last_name": "Lovelace", "email": "ada@snow.edu"}

    async def ready(_review_id):
        return {}

    async def locked(_review_id, callback):
        await callback(row)

    monkeypatch.setattr("app.lib.docs.review_access.grants.ensure", ready)
    monkeypatch.setattr("app.lib.docs.review_access.grants.open_member_emails", emails)
    monkeypatch.setattr("app.lib.docs.review_access.grants.dossier_storage_folder", faculty)
    monkeypatch.setattr("app.lib.docs.review_access.grants.claimed", locked)
    monkeypatch.setattr("app.lib.docs.review_access.push_grant", push_grant)
    monkeypatch.setattr("app.lib.docs.review_access.faculty_storage_folder", AsyncMock(return_value="Ada Lovelace 482913"))
    monkeypatch.setattr("app.lib.docs.review_access.is_storage_folder_taken", AsyncMock(return_value=False))


def test_permanent_failure_stops_after_one_call(monkeypatch):
    calls = {"count": 0}
    row = {"group_id": None, "folder_path": None, "share_attempts": 0}

    def push_grant(*_args):
        calls["count"] += 1
        raise _graph(403, "accessDenied")

    _patch_sync(monkeypatch, row, push_grant)
    asyncio.run(sync_review_access(4))
    asyncio.run(sync_review_access(4))

    assert calls["count"] == 1
    assert row["share_attempts"] == SHARE_ATTEMPT_CAP
    assert "permissions" in row["last_error"]


def test_temporary_failure_says_when_it_will_retry(monkeypatch):
    row = {"group_id": None, "folder_path": None, "share_attempts": 0}

    def push_grant(*_args):
        raise GraphError("Could not share dossier: HTTP 503", raw="unavailable", status=503)

    _patch_sync(monkeypatch, row, push_grant)
    asyncio.run(sync_review_access(4))

    assert row["share_attempts"] == 1
    assert "Retrying automatically in about 2 minutes" in row["last_error"]


def test_refused_address_is_recorded_and_not_retried(monkeypatch):
    row = {"group_id": None, "folder_path": None, "share_attempts": 0}

    def push_grant(*_args):
        return {"group_id": None, "folder_path": "Ada Lovelace/Dossiers", "status": "active",
                "rejected": ["bad@college.edu"]}

    _patch_sync(monkeypatch, row, push_grant)
    asyncio.run(sync_review_access(4))

    assert row["status"] == "failed"
    assert row["share_attempts"] == SHARE_ATTEMPT_CAP
    assert "bad@college.edu" in row["last_error"]
    assert row["folder_path"] == "Ada Lovelace/Dossiers"


def test_summary_flags_dossiers_waiting_on_academic_affairs():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    reviews = group_review_access([{
        "review_id": 7,
        "review_type": "tenure",
        "candidate_first": "Sam",
        "candidate_last": "Lee",
        "status": "failed",
        "last_error": "x",
        "updated_at": now,
        "aa_status": "pending",
        "is_aa_cleared": False,
        "member_first": "Ada",
        "member_last": "Lead",
        "member_email": "ada@snow.edu",
        "member_role": "fet_lead",
        "access_ends_at": None,
    }], now)

    assert reviews[0]["isAwaitingAa"] is True
    assert reviews[0]["aaStatus"] == "pending"
    assert reviews[0]["canRetry"] is True


def _member_row(ends_at, at_forward):
    return {
        "review_id": 9,
        "review_type": "tenure",
        "candidate_first": "Sam",
        "candidate_last": "Lee",
        "status": "active",
        "at_forward": at_forward,
        "at_changed_at": datetime(2026, 10, 1, tzinfo=timezone.utc),
        "member_first": "Ada",
        "member_last": "Lead",
        "member_role": "fet_lead",
        "access_ends_at": ends_at,
    }


def test_open_access_after_the_provost_is_flagged():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    later = datetime(2027, 1, 1, tzinfo=timezone.utc)
    earlier = datetime(2026, 10, 1, tzinfo=timezone.utc)

    assert group_review_access([_member_row(later, True)], now)[0]["isOpenAfterProvost"] is True
    assert group_review_access([_member_row(earlier, True)], now)[0]["isOpenAfterProvost"] is False
    assert group_review_access([_member_row(later, False)], now)[0]["isOpenAfterProvost"] is False
    assert group_review_access([_member_row(later, False)], now)[0]["sentToProvostAt"] is None


def test_stopped_reason_shows_status_and_code_but_not_raw_text():
    error = GraphError("Could not share dossier: invalidRequest: tenant snow0 internal detail", status=400, code="invalidRequest")

    reason = stopped_reason(error)

    assert "HTTP 400, invalidRequest" in reason
    assert "tenant" not in reason


def test_stopped_reason_for_unexpected_error_hides_its_text():
    reason = stopped_reason(KeyError("group_id"))

    assert "unexpected error" in reason
    assert "group_id" not in reason
