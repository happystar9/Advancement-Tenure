import asyncio
from unittest.mock import AsyncMock

import pytest

from app.lib.docs import review_sharepoint_grant as grant
from app.lib.docs.review_access import sync_review_access

ADA = {"faculty_id": 4, "first_name": "Ada", "last_name": "Lovelace", "email": "ada@snow.edu"}
OWN_FOLDER = "Ada Lovelace 482913/Dossiers"


@pytest.fixture
def sync(monkeypatch):
    """Runs one share sync for a review whose grant was last pushed to previous_path."""

    def run(previous_path, is_taken=False):
        pushed = []
        row = {"group_id": None, "folder_path": previous_path, "share_attempts": 0}

        async def locked(_review_id, callback):
            await callback(row)

        def push_grant(emails, folder, owner_email, stale_folder):
            pushed.append((folder, stale_folder))
            return {"group_id": None, "folder_path": folder, "status": "active", "rejected": []}

        module = "app.lib.docs.review_access"
        monkeypatch.setattr(f"{module}.grants.ensure", AsyncMock())
        monkeypatch.setattr(f"{module}.grants.open_member_emails", AsyncMock(return_value=["lead@snow.edu"]))
        monkeypatch.setattr(f"{module}.grants.dossier_storage_folder", AsyncMock(return_value=ADA))
        monkeypatch.setattr(f"{module}.grants.claimed", locked)
        monkeypatch.setattr(f"{module}.push_grant", push_grant)
        monkeypatch.setattr(f"{module}.faculty_storage_folder", AsyncMock(return_value="Ada Lovelace 482913"))
        monkeypatch.setattr(f"{module}.is_storage_folder_taken", AsyncMock(return_value=is_taken))

        asyncio.run(sync_review_access(4))

        return pushed, row

    return run


def test_a_folder_named_only_for_the_person_loses_its_readers(sync):
    pushed, row = sync("Ada Lovelace/Dossiers")

    assert pushed == [(OWN_FOLDER, "Ada Lovelace/Dossiers")]
    assert row["folder_path"] == OWN_FOLDER


def test_the_same_folder_is_not_treated_as_left_over(sync):
    assert sync(OWN_FOLDER)[0] == [(OWN_FOLDER, None)]
    assert sync(OWN_FOLDER.upper())[0] == [(OWN_FOLDER, None)]


def test_a_first_share_has_no_left_over_folder(sync):
    assert sync(None)[0] == [(OWN_FOLDER, None)]


def test_a_left_over_folder_that_is_now_someone_elses_is_left_alone(sync):
    assert sync("Ada Lovelace/Dossiers", is_taken=True)[0] == [(OWN_FOLDER, None)]


def test_push_grant_removes_the_readers_of_the_left_over_folder(monkeypatch):
    permissions = {
        "old": [
            {"id": "lead", "roles": ["read"], "grantedTo": {"user": {"email": "lead@snow.edu"}}},
            {"id": "other-team", "roles": ["read"], "grantedTo": {"user": {"email": "other@snow.edu"}}},
            {"id": "admin", "roles": ["write"], "grantedTo": {"user": {"email": "admin@snow.edu"}}},
        ],
        "new": [],
    }
    deleted = []
    invited = []

    monkeypatch.setattr(grant, "ensure_folders", lambda _folder: None)
    monkeypatch.setattr(grant, "_folder_id", lambda folder: "old" if folder == "Ada Lovelace/Dossiers" else "new")
    monkeypatch.setattr(grant, "_list_permissions", lambda item_id: permissions[item_id])
    monkeypatch.setattr(grant, "_delete_permission", lambda item_id, permission_id: deleted.append((item_id, permission_id)))
    monkeypatch.setattr(grant, "_invite", lambda item_id, email: invited.append((item_id, email)))

    result = grant.push_grant(["lead@snow.edu"], OWN_FOLDER, "Ada@snow.edu", "Ada Lovelace/Dossiers")

    assert deleted == [("old", "lead"), ("old", "other-team")]
    assert invited == [("new", "ada@snow.edu"), ("new", "lead@snow.edu")]
    assert result["folder_path"] == OWN_FOLDER
