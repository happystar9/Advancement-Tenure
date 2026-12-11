import asyncio
from unittest.mock import AsyncMock

import pytest

from app.lib.docs import admin_sharepoint_access as access
from app.lib.docs import review_sharepoint_grant as grant
from app.lib.docs.graph_error import GraphError


def person(permission_id, email, roles, inherited=False):
    permission = {"id": permission_id, "roles": roles, "grantedToV2": {"user": {"email": email}}}

    if inherited:
        permission["inheritedFrom"] = {"id": "parent"}

    return permission


class FakeDrive:
    def __init__(self, tree, permissions):
        self.tree = tree
        self.permissions = permissions
        self.invited = []
        self.deleted = []
        self.rejects = set()

    def install(self, monkeypatch):
        monkeypatch.setattr(access, "_app_root_id", lambda: "root")
        monkeypatch.setattr(access, "_child_folder_ids", lambda item_id: self.tree.get(item_id, []))
        monkeypatch.setattr(access, "_list_permissions", lambda item_id: self.permissions.get(item_id, []))
        monkeypatch.setattr(access, "_invite", self.invite)
        monkeypatch.setattr(access, "_delete_permission", lambda item_id, pid: self.deleted.append((item_id, pid)))

    def invite(self, item_id, email, role):
        if email in self.rejects:
            raise GraphError("Recipient is not valid", status=400, code="invalidRequest")

        self.invited.append((item_id, email, role))


def test_admins_get_edit_access_on_app_files_and_each_folder_with_its_own_sharing(monkeypatch):
    drive = FakeDrive(
        tree={"root": ["person"], "person": ["dossiers", "plain"]},
        permissions={
            "person": [person("p1", "x@college.edu", ["read"], inherited=True)],
            "dossiers": [person("p2", "fet@college.edu", ["read"])],
            "plain": [person("p3", "x@college.edu", ["read"], inherited=True)],
        },
    )
    drive.install(monkeypatch)

    assert access.push_admin_access(["Admin@college.edu"], []) == []

    assert sorted(drive.invited) == [
        ("dossiers", "admin@college.edu", "write"),
        ("root", "admin@college.edu", "write"),
    ]


def test_an_admin_who_already_edits_a_folder_is_not_invited_again(monkeypatch):
    drive = FakeDrive(tree={}, permissions={"root": [person("p1", "admin@college.edu", ["write"])]})
    drive.install(monkeypatch)

    access.push_admin_access(["admin@college.edu"], [])

    assert drive.invited == []


def test_former_admins_lose_their_edit_access_but_keep_other_access(monkeypatch):
    drive = FakeDrive(
        tree={"root": ["dossiers"]},
        permissions={
            "root": [person("p1", "old@college.edu", ["write"])],
            "dossiers": [
                person("p2", "old@college.edu", ["write"]),
                person("p3", "fet@college.edu", ["read"]),
                person("p4", "owner@college.edu", ["owner"]),
            ],
        },
    )
    drive.install(monkeypatch)

    access.push_admin_access([], ["old@college.edu", "owner@college.edu", "fet@college.edu"])

    assert sorted(drive.deleted) == [("dossiers", "p2"), ("root", "p1")]


def test_someone_who_is_an_admin_again_is_not_treated_as_former(monkeypatch):
    drive = FakeDrive(tree={}, permissions={"root": [person("p1", "back@college.edu", ["write"])]})
    drive.install(monkeypatch)

    access.push_admin_access(["back@college.edu"], ["back@college.edu"])

    assert drive.deleted == []
    assert drive.invited == []


def test_an_admin_sharepoint_rejects_is_reported_and_the_rest_are_shared(monkeypatch):
    drive = FakeDrive(tree={}, permissions={})
    drive.rejects = {"ghost@example.com"}
    drive.install(monkeypatch)
    monkeypatch.setattr(access, "is_rejected_recipient", lambda _error: True)

    rejected = access.push_admin_access(["ghost@example.com", "real@college.edu"], [])

    assert rejected == ["ghost@example.com"]
    assert drive.invited == [("root", "real@college.edu", "write")]


def test_nothing_happens_before_app_files_exists(monkeypatch):
    monkeypatch.setattr(access, "_app_root_id", lambda: None)

    assert access.push_admin_access(["admin@college.edu"], []) == []


def test_fet_sync_leaves_admin_editors_on_the_dossier_folder(monkeypatch):
    permissions = [person("admin", "admin@college.edu", ["write"]), person("fet", "gone@college.edu", ["read"])]
    deleted = []
    monkeypatch.setattr(grant, "_list_permissions", lambda _item_id: permissions)
    monkeypatch.setattr(grant, "_delete_permission", lambda _item_id, pid: deleted.append(pid))
    monkeypatch.setattr(grant, "_invite", lambda _item_id, _email: None)

    grant._sync_permissions("item", [])

    assert deleted == ["fet"]


def test_sync_does_nothing_when_sharepoint_is_not_configured(monkeypatch):
    emails = AsyncMock()
    monkeypatch.setattr(access, "_is_configured", lambda: False)
    monkeypatch.setattr(access, "find_active_admin_emails", emails)

    asyncio.run(access.sync_admin_sharepoint_access())

    emails.assert_not_awaited()


def test_sync_pushes_current_and_former_admins(monkeypatch):
    pushed = []
    monkeypatch.setattr(access, "_is_configured", lambda: True)
    monkeypatch.setattr(access, "find_active_admin_emails", AsyncMock(return_value=["a@college.edu"]))
    monkeypatch.setattr(access, "find_former_admin_emails", AsyncMock(return_value=["b@college.edu"]))
    monkeypatch.setattr(access, "push_admin_access", lambda admins, former: pushed.append((admins, former)) or [])

    asyncio.run(access.sync_admin_sharepoint_access())

    assert pushed == [(["a@college.edu"], ["b@college.edu"])]


@pytest.mark.parametrize("permissions, expected", [
    ([person("p", "a@college.edu", ["read"], inherited=True)], False),
    ([person("p", "a@college.edu", ["read"])], True),
    ([], False),
])
def test_own_sharing_means_some_permission_is_not_inherited(permissions, expected):
    assert access.has_own_sharing(permissions) is expected
