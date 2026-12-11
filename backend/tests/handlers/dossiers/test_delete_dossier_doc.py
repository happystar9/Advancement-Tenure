from unittest.mock import AsyncMock

from app.errors import HttpError
from app.handlers.dossiers import dossier_doc_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler


def request():
    return RequestView(params={"facultyId": "12", "docId": "5"}, query={}, body={})


def acting_as(role_name):
    return lambda _req: {"faculty_id": 12, "role_name": role_name, "is_admin": role_name == "admin"}


def stub_delete(monkeypatch, result=None, error=None):
    remove = AsyncMock(return_value=result, side_effect=error)

    monkeypatch.setattr(handler, "require_dossier_editor", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "require_unlocked_dossier", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_faculty_by_id", AsyncMock(return_value={"id": 12}))
    monkeypatch.setattr(handler, "record_audit", AsyncMock())
    monkeypatch.setattr(handler, "delete_faculty_doc", remove)

    return remove


def test_faculty_cannot_remove_academic_affairs_files(monkeypatch):
    remove = stub_delete(monkeypatch, error=HttpError(409, "Only Academic Affairs can remove an MOU/LOA."))
    monkeypatch.setattr(handler, "acting_from_request", acting_as("faculty_member"))

    result = run_handler(handler.handle_delete_dossier_doc(request()))

    assert result["status"] == 409
    assert remove.call_args.kwargs["can_remove_academic_affairs"] is False


def test_admin_may_remove_academic_affairs_files(monkeypatch):
    remove = stub_delete(monkeypatch, {"name": "mou.pdf", "filePaths": []})
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_delete_dossier_doc(request()))

    assert result["status"] == 204
    assert remove.call_args.kwargs["can_remove_academic_affairs"] is True
