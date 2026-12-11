from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.handlers.dossiers import dossier_doc_handlers as doc_handler
from app.lib.dossiers import dossier_permissions
from app.request_view import RequestView
from tests.handler_result import run_handler

FACULTY_ID = 12
OFFICE_ID = 40
ACTION_PLAN_CATEGORY = {"id": 1, "label": "Action Plan for Faculty (Form E)"}


def stub_acting(monkeypatch, role_name, faculty_id, can_add_action_plan):
    acting = {"faculty_id": faculty_id, "role_name": role_name, "is_admin": False}

    monkeypatch.setattr(dossier_permissions, "acting_from_request", lambda _req: acting)
    monkeypatch.setattr(dossier_permissions, "can_add_action_plan", AsyncMock(return_value=can_add_action_plan))
    monkeypatch.setattr(dossier_permissions, "ensure_current_dossier", AsyncMock(return_value=None))


def stub_doc_upload(monkeypatch):
    store = AsyncMock(return_value={"dossierId": 3, "docs": [{"id": 5, "name": "plan"}]})

    monkeypatch.setattr(doc_handler, "find_faculty_by_id", AsyncMock(return_value={"id": FACULTY_ID}))
    monkeypatch.setattr(doc_handler, "find_category_by_id", AsyncMock(return_value=ACTION_PLAN_CATEGORY))
    monkeypatch.setattr(doc_handler, "folder_for_dossier", AsyncMock(return_value="dossiers/12"))
    monkeypatch.setattr(doc_handler, "record_audit", AsyncMock())
    monkeypatch.setattr(doc_handler, "store_dossier_docs", store)

    return store


def doc_request():
    return RequestView(
        params={"facultyId": str(FACULTY_ID)},
        query={},
        body={"categoryId": str(ACTION_PLAN_CATEGORY["id"])},
        files=[SimpleNamespace(buffer=b"%PDF", originalname="plan.pdf")],
    )


def test_chair_can_upload_an_action_plan_for_their_faculty(monkeypatch):
    stub_acting(monkeypatch, "department_chair", OFFICE_ID, can_add_action_plan=True)
    store = stub_doc_upload(monkeypatch)

    result = run_handler(doc_handler.handle_post_dossier_doc(doc_request()))

    assert result["status"] == 201
    store.assert_called_once()


def test_dean_can_upload_an_action_plan_for_their_faculty(monkeypatch):
    stub_acting(monkeypatch, "division_dean", OFFICE_ID, can_add_action_plan=True)
    store = stub_doc_upload(monkeypatch)

    result = run_handler(doc_handler.handle_post_dossier_doc(doc_request()))

    assert result["status"] == 201
    assert store.call_args.args[:2] == (FACULTY_ID, ACTION_PLAN_CATEGORY["id"])


def test_faculty_still_cannot_upload_into_their_own_action_plan(monkeypatch):
    stub_acting(monkeypatch, "faculty_member", FACULTY_ID, can_add_action_plan=False)
    store = stub_doc_upload(monkeypatch)

    result = run_handler(doc_handler.handle_post_dossier_doc(doc_request()))

    assert result["status"] == 400
    assert result["json"]["error"] == "Action Plan for Faculty (Form E) files cannot be uploaded"
    store.assert_not_called()
