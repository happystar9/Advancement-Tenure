from datetime import date, timedelta
from unittest.mock import AsyncMock

from app.handlers.table import patch_review_due_date as handler
from app.request_view import RequestView
from tests.handler_result import run_handler


def request(body, review_id="7"):
    return RequestView(params={"reviewId": review_id}, query={}, body=body)


def acting_as(role_name):
    return lambda _req: {"faculty_id": 1, "role_name": role_name, "is_admin": role_name == "admin"}


def stub_review(monkeypatch, role_name="admin", is_saved=True):
    save = AsyncMock(return_value=is_saved)

    monkeypatch.setattr(handler, "acting_from_request", acting_as(role_name))
    monkeypatch.setattr(handler, "find_review_form_context", AsyncMock(return_value={"id": 7, "candidateName": "Ada Lovelace"}))
    monkeypatch.setattr(handler, "set_step_due_extension", save)
    monkeypatch.setattr(handler, "record_audit", AsyncMock())

    return save


def next_week():
    return (date.today() + timedelta(days=7)).isoformat()


def test_rejects_anyone_but_admin(monkeypatch):
    save = stub_review(monkeypatch, role_name="fet_lead")

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "letter", "dueExtendedTo": next_week()})))

    assert result["status"] == 403
    save.assert_not_called()


def test_rejects_an_unknown_step(monkeypatch):
    save = stub_review(monkeypatch)

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "dossier", "dueExtendedTo": next_week()})))

    assert result["status"] == 400
    save.assert_not_called()


def test_rejects_observation_and_comprehensive_steps(monkeypatch):
    save = stub_review(monkeypatch)

    for step in ("observation", "comprehensive"):
        result = run_handler(handler.handle_patch_review_due_date(request({"step": step, "dueExtendedTo": next_week()})))

        assert result["status"] == 400

    save.assert_not_called()


def test_rejects_a_past_date(monkeypatch):
    save = stub_review(monkeypatch)
    yesterday = (date.today() - timedelta(days=1)).isoformat()

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "packet", "dueExtendedTo": yesterday})))

    assert result["status"] == 400
    save.assert_not_called()


def test_saves_the_step_column(monkeypatch):
    save = stub_review(monkeypatch)
    due = next_week()

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "responses", "dueExtendedTo": due})))

    assert result["status"] == 200
    assert result["json"] == {"reviewId": 7, "step": "responses", "dueExtendedTo": due}
    assert save.call_args.args == (7, "response_due_extended_to", date.fromisoformat(due))


def test_clearing_the_extension_saves_null(monkeypatch):
    save = stub_review(monkeypatch)

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "letter", "dueExtendedTo": None})))

    assert result["status"] == 200
    assert save.call_args.args == (7, "letter_due_extended_to", None)


def test_missing_review_is_not_found(monkeypatch):
    stub_review(monkeypatch, is_saved=False)

    result = run_handler(handler.handle_patch_review_due_date(request({"step": "letter", "dueExtendedTo": next_week()})))

    assert result["status"] == 404


def test_summary_names_the_candidate_and_step():
    step = handler.STEP_DUE_EXTENSIONS["packet"]
    actor = {"personName": "Grace Hopper"}

    extended = handler.due_date_summary(actor, {"candidateName": "Ada Lovelace"}, step, date(2026, 11, 6))
    removed = handler.due_date_summary(actor, {"candidateName": "Ada Lovelace"}, step, None)

    assert extended == "Grace Hopper extended Ada Lovelace's final FET packet due date to 2026-11-06."
    assert removed == "Grace Hopper removed the extension on Ada Lovelace's final FET packet due date."
