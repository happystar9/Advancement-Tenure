
from unittest.mock import AsyncMock

from app.handlers.docs.document_handlers import handle_open_sharepoint_doc
from app.lib.docs import review_sharepoint_grant as grant
from app.request_view import RequestView
from tests.handler_result import run_handler

FACULTY = {"faculty_id": 4, "first_name": "Jane", "last_name": "Doe", "email": "Jane.Doe@college.edu"}
WEB_URL = "https://snow.sharepoint.com/sites/advancement/Shared%20Documents/app-files/plan.docx"
FOLDER = "Jane Doe 482913/Dossiers"


def _graph(monkeypatch, permissions, item_id: str | None = "item-1"):
    calls = {"folders": [], "invited": []}

    def folder_id(folder):
        calls["folders"].append(folder)
        return item_id

    def invite(_item_id, email):
        calls["invited"].append(email)

    monkeypatch.setattr(grant, "_folder_id", folder_id)
    monkeypatch.setattr(grant, "_list_permissions", lambda _item_id: permissions)
    monkeypatch.setattr(grant, "_invite", invite)

    return calls


def test_owner_gets_read_access_to_their_dossier_folder(monkeypatch):
    calls = _graph(monkeypatch, [])

    grant.grant_owner(FOLDER, FACULTY["email"])

    assert calls["folders"] == [FOLDER]
    assert calls["invited"] == ["jane.doe@college.edu"]


def test_owner_with_access_is_not_invited_again(monkeypatch):
    calls = _graph(monkeypatch, [{
        "id": "perm-1",
        "roles": ["read"],
        "grantedTo": {"user": {"email": "jane.doe@college.edu"}},
    }])

    grant.grant_owner(FOLDER, FACULTY["email"])

    assert calls["invited"] == []


def test_owner_without_a_dossier_folder_is_skipped(monkeypatch):
    calls = _graph(monkeypatch, [], item_id=None)

    grant.grant_owner(FOLDER, FACULTY["email"])

    assert calls["invited"] == []


def test_owner_without_an_email_is_skipped(monkeypatch):
    calls = _graph(monkeypatch, [])

    grant.grant_owner(FOLDER, None)

    assert calls["folders"] == []
    assert calls["invited"] == []


def _open(monkeypatch, viewer_id, grant_owner):
    doc = {**FACULTY, "id": 8, "name": "plan.docx", "file_path": "Jane Doe/Dossiers/plan.docx"}

    async def load(_req):
        return doc

    async def audit(_req, _doc):
        return None

    module = "app.handlers.docs.document_handlers"
    monkeypatch.setattr(f"{module}.load_viewable_doc", load)
    monkeypatch.setattr(f"{module}._audit_open", audit)
    monkeypatch.setattr(f"{module}.item_web_url", lambda _path: WEB_URL)
    monkeypatch.setattr(f"{module}.acting_from_request", lambda _req: {"faculty_id": viewer_id})
    monkeypatch.setattr(f"{module}.grant_owner", grant_owner)
    monkeypatch.setattr(f"{module}.faculty_storage_folder", AsyncMock(return_value="Jane Doe 482913"))

    return run_handler(handle_open_sharepoint_doc(RequestView(params={"docId": "8"})))


def test_owner_opening_their_doc_gets_folder_access(monkeypatch):
    granted = []

    result = _open(monkeypatch, 4, lambda folder, email: granted.append((folder, email)))

    assert result == {"status": 302, "url": WEB_URL}
    assert granted == [(FOLDER, "Jane.Doe@college.edu")]


def test_other_viewers_do_not_grant_the_owner(monkeypatch):
    granted = []

    result = _open(monkeypatch, 9, lambda folder, email: granted.append((folder, email)))

    assert result == {"status": 302, "url": WEB_URL}
    assert granted == []


def test_failed_owner_grant_still_opens_the_doc(monkeypatch):
    def fail(_folder, _email):
        raise OSError("Could not share dossier")

    result = _open(monkeypatch, 4, fail)

    assert result == {"status": 302, "url": WEB_URL}
