from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.handlers.dossiers import dossier_review_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

UPLOAD = SimpleNamespace(originalname="mou.pdf", buffer=b"pdf")


def request(files=None):
    return RequestView(params={"facultyId": "12"}, query={}, body={}, files=[UPLOAD] if files is None else files)


def acting_as(role_name):
    return lambda _req: {"faculty_id": 1, "role_name": role_name, "is_admin": role_name == "admin"}


def stub_storage(monkeypatch, category_ids=None):
    store = AsyncMock(return_value={"dossierId": 8, "docs": [{"id": 5, "name": "mou.pdf"}]})
    ids = category_ids or {"MOUs/LOAs": 3, "Annual Evaluations": 4}

    async def find_category(label):
        return ids.get(label)

    monkeypatch.setattr(handler, "find_faculty_by_id", AsyncMock(return_value={"id": 12}))
    monkeypatch.setattr(handler, "find_category_id_by_label", find_category)
    monkeypatch.setattr(handler, "folder_for_dossier", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "record_audit", AsyncMock())
    monkeypatch.setattr(handler, "store_dossier_docs", store)

    return store


def test_rejects_faculty_uploading_an_mou(monkeypatch):
    store = stub_storage(monkeypatch)
    monkeypatch.setattr(handler, "acting_from_request", acting_as("faculty_member"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "mou"))

    assert result["status"] == 403
    store.assert_not_called()


def test_admin_mou_upload_goes_into_the_mou_category(monkeypatch):
    store = stub_storage(monkeypatch)
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "mou"))

    assert result["status"] == 201
    assert store.call_args.args[:3] == (12, 3, None)
    assert store.call_args.kwargs["is_from_academic_affairs"] is True


def test_admin_annual_upload_goes_into_annual_evaluations(monkeypatch):
    store = stub_storage(monkeypatch)
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "annual-evaluations"))

    assert result["status"] == 201
    assert store.call_args.args[:3] == (12, 4, None)
    assert store.call_args.kwargs["is_from_academic_affairs"] is True


def test_annual_upload_falls_back_to_the_older_category_name(monkeypatch):
    store = stub_storage(monkeypatch, {"Annual Reviews": 9})
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "annual-evaluations"))

    assert result["status"] == 201
    assert store.call_args.args[1] == 9


def test_requires_a_file(monkeypatch):
    stub_storage(monkeypatch)
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request([]), "mou"))

    assert result["status"] == 400


def test_admin_action_plan_upload_goes_into_the_action_plan_category(monkeypatch):
    store = stub_storage(monkeypatch, {"Action Plan for Faculty (Form E)": 6})
    monkeypatch.setattr(handler, "acting_from_request", acting_as("admin"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "action-plan"))

    assert result["status"] == 201
    assert store.call_args.args[:3] == (12, 6, None)


def test_rejects_a_chair_using_the_admin_action_plan_upload(monkeypatch):
    store = stub_storage(monkeypatch, {"Action Plan for Faculty (Form E)": 6})
    monkeypatch.setattr(handler, "acting_from_request", acting_as("department_chair"))

    result = run_handler(handler.handle_post_dossier_aa_upload(request(), "action-plan"))

    assert result["status"] == 403
    store.assert_not_called()
