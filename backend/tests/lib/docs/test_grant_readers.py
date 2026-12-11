import pytest

from app.lib.docs import review_sharepoint_grant as grant
from app.lib.docs.graph_error import GraphError

FOLDER = "Jane Doe/Reviews/FET Tenure 2026"


def _graph(monkeypatch, permissions, item_id: str | None = "item-1"):
    calls = {"ensured": [], "invited": []}

    monkeypatch.setattr(grant, "ensure_folders", lambda folder: calls["ensured"].append(folder))
    monkeypatch.setattr(grant, "_folder_id", lambda _folder: item_id)
    monkeypatch.setattr(grant, "_list_permissions", lambda _item_id: permissions)
    monkeypatch.setattr(grant, "_invite", lambda _item_id, email: calls["invited"].append(email))

    return calls


def test_new_readers_are_invited_to_the_folder(monkeypatch):
    calls = _graph(monkeypatch, [])

    assert grant.grant_readers(FOLDER, ["President@College.edu"]) == []
    assert calls["ensured"] == [FOLDER]
    assert calls["invited"] == ["president@college.edu"]


def test_existing_readers_are_not_invited_again(monkeypatch):
    calls = _graph(monkeypatch, [{"id": "perm-1", "roles": ["read"], "grantedTo": {"user": {"email": "president@college.edu"}}}])

    grant.grant_readers(FOLDER, ["president@college.edu"])

    assert calls["invited"] == []


def test_no_emails_touches_nothing(monkeypatch):
    calls = _graph(monkeypatch, [])

    assert grant.grant_readers(FOLDER, [None, " "]) == []
    assert calls["ensured"] == []


def test_missing_folder_after_creating_it_is_an_error(monkeypatch):
    _graph(monkeypatch, [], item_id=None)

    with pytest.raises(OSError):
        grant.grant_readers(FOLDER, ["president@college.edu"])


def test_rejected_recipients_are_reported(monkeypatch):
    _graph(monkeypatch, [])
    monkeypatch.setattr(grant, "is_rejected_recipient", lambda _error: True)

    def reject(_item_id, _email):
        raise GraphError("Could not share dossier", "bad recipient", 400, "invalidRequest")

    monkeypatch.setattr(grant, "_invite", reject)

    assert grant.grant_readers(FOLDER, ["outside@example.com"]) == ["outside@example.com"]
