from unittest.mock import AsyncMock

from app.handlers.dossiers import dossier_review_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler


def request(decision, body=None):
    return RequestView(params={"facultyId": "12", "decision": decision}, query={}, body=body or {}, files=[])


def stub_decision(monkeypatch, dossier):
    record = AsyncMock(return_value=True)

    monkeypatch.setattr(handler, "require_aa_admin", lambda _req: None)
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {"staff_id": 3})
    monkeypatch.setattr(handler, "find_current_aa_dossier", AsyncMock(return_value=dossier))
    monkeypatch.setattr(handler, "current_dossier_due", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "record_aa_decision", record)
    monkeypatch.setattr(handler, "share_with_fet", AsyncMock())
    monkeypatch.setattr(handler, "copy_finished_dossier_quietly", AsyncMock())
    monkeypatch.setattr(handler, "find_faculty_by_id", AsyncMock(return_value={"id": 12}))
    monkeypatch.setattr(handler, "record_audit", AsyncMock())
    monkeypatch.setattr(handler, "notify_dossier_decision", AsyncMock())

    return record


def test_approves_a_dossier_before_its_review_or_fet_exists(monkeypatch):
    record = stub_decision(monkeypatch, {"id": 8, "aa_status": "pending", "review_id": None})

    result = run_handler(handler.handle_post_dossier_aa_decision(request("approve")))

    assert result["status"] == 200
    record.assert_called_once()


def test_approves_a_dossier_whose_review_has_no_fet_yet(monkeypatch):
    dossier = {"id": 8, "aa_status": "pending", "review_id": 4, "review_type": "tenure"}
    record = stub_decision(monkeypatch, dossier)

    result = run_handler(handler.handle_post_dossier_aa_decision(request("approve")))

    assert result["status"] == 200
    record.assert_called_once()


def test_can_return_a_dossier_before_its_fet_exists(monkeypatch):
    record = stub_decision(monkeypatch, {"id": 8, "aa_status": "pending", "review_id": None})

    result = run_handler(handler.handle_post_dossier_aa_decision(request("return", {"note": "Add your CV"})))

    assert result["status"] == 200
    record.assert_called_once()


def test_needs_review_decision_reads_the_dossier_status_without_a_review():
    assert handler.needs_review_decision({"review_id": None, "aa_status": "pending"}) is True
    assert handler.needs_review_decision({"review_id": None, "aa_status": None}) is False
    assert handler.needs_review_decision({"review_id": 4, "review_type": "annual", "aa_status": "pending"}) is False
