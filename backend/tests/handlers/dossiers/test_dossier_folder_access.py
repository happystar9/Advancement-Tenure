from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.handlers.dossiers import dossier_doc_handlers as doc_handler
from app.handlers.dossiers import dossier_folder_handlers as folder_handler
from app.lib.dossiers import dossier_permissions
from app.request_view import RequestView
from tests.handler_result import run_handler

OWNER_ID = 12
OTHER_FACULTY_ID = 99


def acting_as(role_name, faculty_id):
    return lambda _req: {"faculty_id": faculty_id, "role_name": role_name, "is_admin": role_name == "admin"}


def stub_permissions(monkeypatch, role_name, faculty_id):
    monkeypatch.setattr(dossier_permissions, "acting_from_request", acting_as(role_name, faculty_id))
    monkeypatch.setattr(dossier_permissions, "can_add_action_plan", AsyncMock(return_value=False))
    monkeypatch.setattr(dossier_permissions, "ensure_current_dossier", AsyncMock(return_value=None))


def stub_folder_create(monkeypatch):
    insert = AsyncMock(return_value={"dossierId": 1, "folder": {"id": 3, "name": "Notes"}})

    monkeypatch.setattr(folder_handler, "find_faculty_by_id", AsyncMock(return_value={"id": OWNER_ID}))
    monkeypatch.setattr(folder_handler, "find_category_by_id", AsyncMock(return_value={"id": 2, "label": "Teaching"}))
    monkeypatch.setattr(folder_handler, "record_audit", AsyncMock())
    monkeypatch.setattr(folder_handler, "insert_dossier_folder", insert)

    return insert


def folder_create_request():
    return RequestView(
        params={"facultyId": str(OWNER_ID)},
        query={},
        body={"categoryId": 2, "name": "Notes"},
    )


def stub_folder_upload(monkeypatch):
    save = AsyncMock(return_value="path/file.pdf")

    monkeypatch.setattr(doc_handler, "find_faculty_by_id", AsyncMock(return_value={"id": OWNER_ID}))
    monkeypatch.setattr(doc_handler, "find_category_by_id", AsyncMock(return_value={"id": 2, "label": "Teaching"}))
    monkeypatch.setattr(doc_handler, "save_file", save)
    monkeypatch.setattr(doc_handler, "insert_dossier_folder_upload", AsyncMock())

    return save


def folder_upload_request():
    file = SimpleNamespace(buffer=b"%PDF", originalname="Notes/file.pdf")

    return RequestView(
        params={"facultyId": str(OWNER_ID)},
        query={},
        body={"categoryId": "2", "relativePath": ["Notes/file.pdf"]},
        files=[file],
    )


def test_other_faculty_cannot_create_folder_in_dossier(monkeypatch):
    stub_permissions(monkeypatch, "faculty_member", OTHER_FACULTY_ID)
    insert = stub_folder_create(monkeypatch)

    result = run_handler(folder_handler.handle_post_dossier_folder(folder_create_request()))

    assert result["status"] == 403
    insert.assert_not_called()


def test_owner_can_create_folder_in_own_dossier(monkeypatch):
    stub_permissions(monkeypatch, "faculty_member", OWNER_ID)
    insert = stub_folder_create(monkeypatch)

    result = run_handler(folder_handler.handle_post_dossier_folder(folder_create_request()))

    assert result["status"] == 201
    insert.assert_called_once()


def test_other_faculty_cannot_upload_folder_to_dossier(monkeypatch):
    stub_permissions(monkeypatch, "faculty_member", OTHER_FACULTY_ID)
    save = stub_folder_upload(monkeypatch)

    result = run_handler(doc_handler.handle_post_dossier_folder_upload(folder_upload_request()))

    assert result["status"] == 403
    save.assert_not_called()
