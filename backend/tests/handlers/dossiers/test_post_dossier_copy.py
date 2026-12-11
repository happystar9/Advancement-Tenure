from unittest.mock import AsyncMock

from app.errors import HttpError
from app.handlers.dossiers import dossier_cycle_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler


def request():
    return RequestView(
        params={"facultyId": "12"},
        query={"facultyId": "12", "role": "faculty_member"},
        body={"sourceDossierId": 4, "categoryIds": [3], "folderIds": [], "docIds": []},
    )


def test_handler_rejects_an_annual_source(monkeypatch):
    monkeypatch.setattr(handler, "require_dossier_editor", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "require_unlocked_dossier", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_copy_source", AsyncMock(
        side_effect=HttpError(400, "Past annual reviews cannot be copied"),
    ))

    result = run_handler(handler.handle_post_dossier_copy(request()))

    assert result["status"] == 400
    assert result["json"]["error"] == "Past annual reviews cannot be copied"


def test_handler_rejects_a_blocked_category(monkeypatch):
    monkeypatch.setattr(handler, "require_dossier_editor", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "require_unlocked_dossier", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_copy_source", AsyncMock(return_value={
        "academicYear": "2024–25",
        "dossierId": 4,
    }))
    monkeypatch.setattr(handler, "load_copy_context", AsyncMock(return_value={
        "currentDossierId": 8,
        "sourceFolders": [],
        "sourceDocs": [{
            "id": 1,
            "categoryId": 3,
            "folderId": None,
            "name": "eval.pdf",
            "label": "Annual evaluations",
            "filePath": "files/1",
            "docTypeId": 1,
            "isSample": False,
            "isLocked": False,
            "createdAt": "2024-01-01T00:00:00",
        }],
        "destFolders": [],
        "destDocs": [],
    }))
    monkeypatch.setattr(handler, "find_dossier_categories", AsyncMock(return_value=[
        {"id": 3, "label": "Annual evaluations"},
    ]))

    result = run_handler(handler.handle_post_dossier_copy(request()))

    assert result["status"] == 400
    assert result["json"]["error"] == "Those items cannot be copied"


def stub_copy_source(monkeypatch, dest_docs):
    monkeypatch.setattr(handler, "require_dossier_editor", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "require_unlocked_dossier", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_copy_source", AsyncMock(return_value={
        "academicYear": "2024–25",
        "dossierId": 4,
    }))
    monkeypatch.setattr(handler, "load_copy_context", AsyncMock(return_value={
        "currentDossierId": 8,
        "sourceFolders": [{"id": 20, "categoryId": 3, "parentId": None, "name": "Fall", "label": "Other"}],
        "sourceDocs": [{
            "id": 1,
            "categoryId": 3,
            "folderId": 20,
            "name": "notes.pdf",
            "label": "Other",
            "filePath": "files/1",
            "docTypeId": 1,
            "isSample": False,
            "isLocked": False,
            "createdAt": "2024-01-01T00:00:00",
        }],
        "destFolders": [],
        "destDocs": dest_docs,
    }))
    monkeypatch.setattr(handler, "find_dossier_categories", AsyncMock(return_value=[
        {"id": 3, "label": "Other"},
    ]))


def test_preview_lists_paths_with_display_names(monkeypatch):
    stub_copy_source(monkeypatch, [])

    result = run_handler(handler.handle_post_dossier_copy_preview(request()))

    assert result["status"] == 200
    assert result["json"]["replacesLetter"] is False
    assert [line["path"] for line in result["json"]["lines"]] == [
        "Additional Materials / Fall",
        "Additional Materials / Fall / notes.pdf",
    ]


def test_preview_returns_plan_errors_without_failing(monkeypatch):
    stub_copy_source(monkeypatch, [])
    empty = RequestView(
        params={"facultyId": "12"},
        query={"facultyId": "12", "role": "faculty_member"},
        body={"sourceDossierId": 4, "categoryIds": [], "folderIds": [], "docIds": []},
    )

    result = run_handler(handler.handle_post_dossier_copy_preview(empty))

    assert result["status"] == 200
    assert result["json"]["error"] == "Select a file or folder to copy"
