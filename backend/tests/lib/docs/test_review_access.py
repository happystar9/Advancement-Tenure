import asyncio
import logging
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.docs import review_sharepoint_grant as grant
from app.lib.docs.graph_error import GraphError
from app.lib.docs.review_access import require_review_access, sync_review_access
from app.lib.docs.review_access_window import (
    access_end_for_member,
    acting_needs_window,
    grant_end,
    months_after,
    needs_new_window,
    revoke_end,
    six_months_after,
)
from app.request_view import RequestView


def test_six_months_keeps_the_day_when_it_exists():
    start = datetime(2026, 1, 31, 15, 0, tzinfo=timezone.utc)

    assert six_months_after(start) == datetime(2026, 7, 31, 15, 0, tzinfo=timezone.utc)


def test_six_months_clamps_to_the_shorter_month():
    start = datetime(2026, 8, 31, tzinfo=timezone.utc)

    assert six_months_after(start) == datetime(2027, 2, 28, tzinfo=timezone.utc)


def test_existing_member_keeps_the_original_end():
    current = datetime(2026, 12, 1, tzinfo=timezone.utc)
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)

    assert access_end_for_member(current, now) == current
    assert access_end_for_member(None, now) == six_months_after(now)


def test_grant_renews_only_missing_or_ended_windows():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    future = datetime(2027, 1, 1, tzinfo=timezone.utc)
    past = datetime(2026, 1, 1, tzinfo=timezone.utc)

    assert needs_new_window(None, now)
    assert needs_new_window(past, now)
    assert not needs_new_window(future, now)


def test_chosen_people_get_the_requested_length_and_others_lose_access():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    past = datetime(2026, 1, 1, tzinfo=timezone.utc)

    assert grant_end(None, True, 3, now) == months_after(now, 3)
    assert grant_end(past, False, 6, now) == past
    closed = grant_end(None, False, 6, now)
    assert closed < now
    assert needs_new_window(closed, now)


def test_revoke_closes_open_windows_and_keeps_ended_ones():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    future = datetime(2027, 1, 1, tzinfo=timezone.utc)
    past = datetime(2026, 1, 1, tzinfo=timezone.utc)

    assert revoke_end(past, now) == past

    for current in (future, None):
        closed = revoke_end(current, now)
        assert closed < now
        assert needs_new_window(closed, now)


def test_only_fet_roles_use_the_review_window():
    assert acting_needs_window("fet_member", False)
    assert acting_needs_window("fet_lead", False)
    assert not acting_needs_window("fet_member", True)
    assert not acting_needs_window("division_dean", False)


def _identity(role, faculty_id):
    return RequestView(identity={
        "activeRole": role,
        "allowedRoles": [role],
        "facultyId": faculty_id,
    })


def test_expired_fet_member_cannot_open_another_dossier(monkeypatch):
    async def no_assignments(*_args):
        return set()

    monkeypatch.setattr(
        "app.lib.docs.review_access.grants.open_review_faculty_ids",
        no_assignments,
    )
    with pytest.raises(HttpError) as raised:
        asyncio.run(require_review_access(_identity("fet_member", 4), 9))

    assert raised.value.status_code == 403


def test_assigned_fet_member_can_open_that_dossier(monkeypatch):
    async def assignments(*_args):
        return {9}

    monkeypatch.setattr(
        "app.lib.docs.review_access.grants.open_review_faculty_ids",
        assignments,
    )

    asyncio.run(require_review_access(_identity("fet_member", 4), 9))


def test_fet_member_reads_only_the_review_they_are_on(monkeypatch):
    async def open_reviews(*_args):
        return {5}

    monkeypatch.setattr(
        "app.lib.docs.review_access.grants.open_review_ids",
        open_reviews,
    )

    asyncio.run(require_review_access(_identity("fet_member", 4), 9, 5))

    with pytest.raises(HttpError) as raised:
        asyncio.run(require_review_access(_identity("fet_member", 4), 9, 6))

    assert raised.value.status_code == 403


def _faculty_lookup(monkeypatch, people):
    async def find(faculty_id):
        return people.get(faculty_id)

    monkeypatch.setattr("app.lib.docs.review_access.find_faculty_by_id", find)


def test_dean_is_not_limited_by_the_fet_window(monkeypatch):
    def fail(*_args):
        raise AssertionError("dean access should not query the FET window")

    monkeypatch.setattr("app.lib.docs.review_access.grants.open_review_faculty_ids", fail)
    _faculty_lookup(monkeypatch, {
        3: {"id": 3, "division": "Science", "officeName": "division_dean"},
        9: {"id": 9, "division": "Science"},
    })

    asyncio.run(require_review_access(_identity("division_dean", 3), 9))


def test_faculty_member_can_open_only_their_own_dossier():
    asyncio.run(require_review_access(_identity("faculty_member", 4), 4))

    with pytest.raises(HttpError) as raised:
        asyncio.run(require_review_access(_identity("faculty_member", 4), 9))

    assert raised.value.status_code == 403


def test_staff_roles_open_any_dossier():
    for role in ("provost", "president", "atc", "board_of_trustees"):
        asyncio.run(require_review_access(RequestView(identity={
            "activeRole": role,
            "allowedRoles": [role],
            "staffId": 2,
        }), 9))


def test_chair_outside_their_department_is_refused(monkeypatch):
    _faculty_lookup(monkeypatch, {
        3: {"id": 3, "department": "Biology", "officeName": "department_chair"},
        9: {"id": 9, "department": "History"},
    })

    with pytest.raises(HttpError) as raised:
        asyncio.run(require_review_access(_identity("department_chair", 3), 9))

    assert raised.value.status_code == 403


def test_signed_out_request_is_refused():
    with pytest.raises(HttpError) as raised:
        asyncio.run(require_review_access(RequestView(identity=None), 9))

    assert raised.value.status_code == 403


ADA = {"faculty_id": 4, "first_name": "Ada", "last_name": "Lovelace", "email": "ada@snow.edu"}


@pytest.fixture(autouse=True)
def stored_folder(monkeypatch):
    """Ada's own folder; no earlier folder belongs to anyone else unless a test says so."""
    monkeypatch.setattr("app.lib.docs.review_access.faculty_storage_folder", AsyncMock(return_value="Ada Lovelace 482913"))
    monkeypatch.setattr("app.lib.docs.review_access.is_storage_folder_taken", AsyncMock(return_value=False))


def test_failed_share_logs_the_sharepoint_call(monkeypatch, caplog):
    async def ready(_review_id):
        return {}

    async def faculty(_review_id):
        return ADA

    async def locked(_review_id, callback):
        await callback({"group_name": "faculty-review-4", "group_id": None, "folder_path": None})

    def push_grant(*_args):
        raise GraphError("Could not share dossier: HTTP 404", raw="The user does not exist or is not unique.", status=404)

    monkeypatch.setattr("app.lib.docs.review_access.grants.ensure", ready)
    monkeypatch.setattr("app.lib.docs.review_access.grants.open_member_emails", ready)
    monkeypatch.setattr("app.lib.docs.review_access.grants.dossier_storage_folder", faculty)
    monkeypatch.setattr("app.lib.docs.review_access.grants.claimed", locked)
    monkeypatch.setattr("app.lib.docs.review_access.push_grant", push_grant)

    with caplog.at_level(logging.WARNING):
        asyncio.run(sync_review_access(4))

    assert "Review 4 dossier share failed (stopped, needs Retry sharing)" in caplog.text
    assert "The user does not exist or is not unique." in caplog.text


def test_share_stops_calling_sharepoint_after_three_failures(monkeypatch):
    calls = {"count": 0}
    row = {"group_id": None, "folder_path": None, "share_attempts": 0}

    async def emails(_review_id):
        return ["ada@college.edu"]

    async def faculty(_review_id):
        return ADA

    async def ready(_review_id):
        return {}

    async def locked(_review_id, callback):
        await callback(row)

    def push_grant(*_args):
        calls["count"] += 1
        raise GraphError("Could not share dossier: HTTP 503", raw="unavailable", status=503)

    monkeypatch.setattr("app.lib.docs.review_access.grants.ensure", ready)
    monkeypatch.setattr("app.lib.docs.review_access.grants.open_member_emails", emails)
    monkeypatch.setattr("app.lib.docs.review_access.grants.dossier_storage_folder", faculty)
    monkeypatch.setattr("app.lib.docs.review_access.grants.claimed", locked)
    monkeypatch.setattr("app.lib.docs.review_access.push_grant", push_grant)

    for _attempt in range(3):
        asyncio.run(sync_review_access(4))

    assert calls["count"] == 3
    assert row["share_attempts"] == 3
    assert row["status"] == "failed"
    assert "on 3 tries in a row" in row["last_error"]

    asyncio.run(sync_review_access(4))

    assert calls["count"] == 3

    asyncio.run(sync_review_access(4, should_reset_attempts=True))

    assert calls["count"] == 4
    assert row["share_attempts"] == 1


def test_grant_shares_through_graph_and_revoke_removes_direct_readers(monkeypatch):
    permissions = [
        {
            "id": "inherited",
            "roles": ["read"],
            "inheritedFrom": {"id": "parent"},
            "grantedTo": {"user": {"email": "old@college.edu"}},
        },
        {
            "id": "owner",
            "roles": ["owner"],
            "grantedTo": {"user": {"email": "owner@college.edu"}},
        },
    ]
    invited = []

    def list_permissions(_item_id):
        return [dict(item) for item in permissions]

    def invite(_item_id, email):
        invited.append(email)
        permissions.append({
            "id": "perm-" + email,
            "roles": ["read"],
            "grantedTo": {"user": {"email": email}},
        })

    def delete_permission(_item_id, permission_id):
        remaining = [item for item in permissions if item["id"] != permission_id]
        permissions[:] = remaining

    monkeypatch.setattr(grant, "ensure_folders", lambda _folder: None)
    monkeypatch.setattr(grant, "_folder_id", lambda _folder: "item-1")
    monkeypatch.setattr(grant, "_list_permissions", list_permissions)
    monkeypatch.setattr(grant, "_invite", invite)
    monkeypatch.setattr(grant, "_delete_permission", delete_permission)
    folder = "Jane Doe 482913/Dossiers"

    opened = grant.push_grant(["Ada@college.edu"], folder, "Jane.Doe@college.edu")

    assert opened["status"] == "active"
    assert opened["folder_path"] == folder
    assert invited == ["ada@college.edu", "jane.doe@college.edu"]
    assert any(item["id"] == "inherited" for item in permissions)
    assert any(item["id"] == "owner" for item in permissions)

    closed = grant.push_grant([], folder, "Jane.Doe@college.edu")

    assert closed["status"] == "revoked"
    assert all(item["id"] != "perm-ada@college.edu" for item in permissions)
    assert any(item["id"] == "perm-jane.doe@college.edu" for item in permissions)
    assert any(item["id"] == "inherited" for item in permissions)
    assert any(item["id"] == "owner" for item in permissions)
