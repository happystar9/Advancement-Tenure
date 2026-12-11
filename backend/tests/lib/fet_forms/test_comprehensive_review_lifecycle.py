import asyncio
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import comprehensive_review_handlers as delete_file_handler
from app.handlers.fet_forms import comprehensive_review_handlers as reopen_handler
from app.lib.fet_forms import form_uploads
from app.handlers.fet_forms import post_form_d_acknowledgment as ack_handler
from app.lib.fet_forms import review_form_access as access
from app.repositories.fet_forms import comprehensive_review_repository as repository
from app.request_view import RequestView


class ReviewStore:
    def __init__(self, source="form", status="submitted", forwarded=False, kind="group"):
        self.row: Any = {
            "id": 1, "review_id": 7, "source": source, "status": status, "kind": kind,
            "payload": {"criteria": {"teaching": "retained"}} if source == "form" else None,
            "doc_id": 9 if source == "file" else None,
        }
        self.forwarded = forwarded
        self.acks: dict[int, bool | None] = {6: True, 7: True}
        self.doc_submitted = status == "submitted"

    async def transaction(self, work):
        return await work(self)

    async def query(self, sql, params):
        sql = " ".join(sql.split())
        rows = []
        if sql.startswith("SELECT fet_forward"):
            rows = [{"fet_forward": self.forwarded, "ended_early_at": None}]
        elif sql.startswith("SELECT") and "FROM comprehensive_review" in sql:
            rows = [dict(self.row)] if self.row else []
        elif sql.startswith("UPDATE comprehensive_review SET source"):
            source, payload, doc_id, actor, row_id, from_status = params
            if self.row and self.row["id"] == row_id and self.row["status"] == from_status:
                self.row.update(source=source, payload=payload, doc_id=doc_id, status="draft", submitted_at=None)
                rows = [dict(self.row)]
        elif sql.startswith("UPDATE comprehensive_review") and "status = 'submitted'" in sql:
            if self.row["status"] == "draft":
                self.row["status"] = "submitted"
                rows = [dict(self.row)]
        elif sql.startswith("UPDATE doc"):
            self.doc_submitted = "is_submitted = TRUE" in sql
        elif sql.startswith("SELECT file_path FROM doc"):
            if "file_path = ANY" in sql:
                rows = []
            elif self.row and self.row.get("doc_id"):
                rows = [{"file_path": "review.pdf"}]
        elif sql.startswith("DELETE FROM comprehensive_review"):
            self.row = None
        elif sql.startswith("DELETE FROM dossier_doc") or sql.startswith("DELETE FROM doc"):
            rows = []
        elif sql.startswith("UPDATE fac_review"):
            if "form_d_ack_status = NULL" in sql:
                self.acks = {key: None for key in self.acks}
            elif "form_d_ack_status = TRUE" in sql:
                review_id, actor_id = params
                if review_id == self.row["review_id"] and actor_id == 6:
                    self.acks[actor_id] = True
            else:
                self.acks[params[1]] = params[0]
        else:
            raise AssertionError(f"Unexpected query: {sql}")
        return SimpleNamespace(rows=rows)


@pytest.mark.parametrize("source", ["form", "file"])
def test_reopen_preserves_review_clears_every_ack_and_resubmission_requires_new_ack(monkeypatch, source):
    store = ReviewStore(source=source)
    original = dict(store.row)
    monkeypatch.setattr(repository, "with_transaction", store.transaction)
    monkeypatch.setattr(ack_handler, "with_transaction", store.transaction)
    monkeypatch.setattr(ack_handler, "require_fet_assignment", AsyncMock(return_value={"facReviewId": 7, "review": {"id": 1}}))
    monkeypatch.setattr(ack_handler, "require_letter_stance_unlocked", AsyncMock())
    monkeypatch.setattr(ack_handler, "load_comprehensive_payload", AsyncMock(return_value={}))
    refresh_pdf = AsyncMock()
    monkeypatch.setattr(ack_handler, "refresh_group_comprehensive_pdf", refresh_pdf)
    queued_pdf_work = []
    monkeypatch.setattr(ack_handler, "run_in_background_in_order", lambda key, make: queued_pdf_work.append(make))
    monkeypatch.setattr(ack_handler, "notify_comprehensive_marked", AsyncMock())
    req = RequestView(params={"reviewId": "7"}, body={"status": "acknowledged"})

    row = asyncio.run(repository.reopen_group_review(7, 6))
    assert row["status"] == "draft"
    assert row["payload"] == original["payload"]
    assert row["doc_id"] == original["doc_id"]
    assert store.acks == {6: None, 7: None}
    if source == "file":
        assert store.doc_submitted is False

    with pytest.raises(HttpError) as error:
        asyncio.run(ack_handler.handle_post_form_d_acknowledgment(req))
    assert error.value.status_code == 409
    assert store.acks == {6: None, 7: None}

    asyncio.run(repository.submit_row(row, 6))
    assert store.row["status"] == "submitted"
    assert store.acks == {6: True, 7: None}
    asyncio.run(ack_handler.handle_post_form_d_acknowledgment(req))
    assert store.acks == {6: True, 7: True}
    refresh_pdf.assert_not_awaited()
    asyncio.run(queued_pdf_work[0]())
    refresh_pdf.assert_awaited_once_with(7)
    if source == "file":
        assert store.doc_submitted is True


@pytest.mark.parametrize("source", ["form", "file"])
@pytest.mark.parametrize("kind", ["group", "additional"])
def test_group_submission_acknowledges_only_the_submitting_lead(monkeypatch, source, kind):
    store = ReviewStore(source=source, status="draft", kind=kind)
    store.acks = {6: None, 7: None}
    monkeypatch.setattr(repository, "with_transaction", store.transaction)

    row = asyncio.run(repository.submit_row(store.row, 6))

    assert row["status"] == "submitted"
    assert store.acks == {6: True if kind == "group" else None, 7: None}


def test_submission_by_an_admin_does_not_acknowledge_for_the_assigned_lead(monkeypatch):
    store = ReviewStore(status="draft")
    store.acks = {6: None, 7: None}
    monkeypatch.setattr(repository, "with_transaction", store.transaction)

    asyncio.run(repository.submit_row(store.row, 99))

    assert store.acks == {6: None, 7: None}


@pytest.mark.parametrize("status,forwarded,code", [("draft", False, 409), ("submitted", True, 409)])
def test_reopen_rejects_drafts_and_forwarded_packets_without_clearing_acks(monkeypatch, status, forwarded, code):
    store = ReviewStore(status=status, forwarded=forwarded)
    monkeypatch.setattr(repository, "with_transaction", store.transaction)
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.reopen_group_review(7, 6))
    assert error.value.status_code == code
    assert store.row["status"] == status
    assert store.acks == {6: True, 7: True}


def test_reopen_missing_review_returns_404(monkeypatch):
    store = ReviewStore()
    store.row = None
    monkeypatch.setattr(repository, "with_transaction", store.transaction)
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.reopen_group_review(7, 6))
    assert error.value.status_code == 404


def test_in_flight_draft_save_cannot_overwrite_a_submitted_review():
    store = ReviewStore()
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.update_draft(store, 1, "form", {}, None, 7))
    assert error.value.status_code == 409
    assert store.row["status"] == "submitted"


@pytest.mark.parametrize("role,allowed", [("fet_member", False), ("fet_lead", True)])
def test_reopen_endpoint_checks_the_assigned_submitter_role(monkeypatch, role, allowed):
    monkeypatch.setattr(access, "require_actor", AsyncMock(return_value={"actor": {"id": 6}, "isAdmin": False}))
    monkeypatch.setattr(access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "approved",
    }))
    monkeypatch.setattr(access, "find_assignment_roles", AsyncMock(return_value=[{"roleName": role}]))
    reopen = AsyncMock(return_value={"id": 1})
    monkeypatch.setattr(reopen_handler, "reopen_group_review", reopen)
    monkeypatch.setattr(reopen_handler, "require_letter_stance_unlocked", AsyncMock())
    monkeypatch.setattr(reopen_handler, "load_comprehensive_payload", AsyncMock(return_value={"record": {"status": "draft"}}))
    monkeypatch.setattr(reopen_handler, "record_audit", AsyncMock())
    req = RequestView(params={"reviewId": "7"})
    if allowed:
        result = asyncio.run(reopen_handler.handle_post_comprehensive_review_reopen(req))
        assert result["json"]["record"]["status"] == "draft"
        reopen.assert_awaited_once_with(7, 6)
    else:
        with pytest.raises(HttpError) as error:
            asyncio.run(reopen_handler.handle_post_comprehensive_review_reopen(req))
        assert error.value.status_code == 403
        reopen.assert_not_awaited()


def test_delete_group_file_removes_the_row_doc_and_acknowledgments(monkeypatch):
    store = ReviewStore(source="file", status="draft")
    monkeypatch.setattr(repository, "with_transaction", store.transaction)
    removed = asyncio.run(repository.delete_group_file(7))
    assert removed["id"] == 1
    assert store.row is None
    assert store.acks == {6: None, 7: None}


def test_delete_group_file_rejects_online_forms_and_forwarded_packets(monkeypatch):
    online = ReviewStore(source="form", status="draft")
    monkeypatch.setattr(repository, "with_transaction", online.transaction)
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.delete_group_file(7))
    assert error.value.status_code == 409
    assert online.row["source"] == "form"

    forwarded = ReviewStore(source="file", forwarded=True)
    monkeypatch.setattr(repository, "with_transaction", forwarded.transaction)
    with pytest.raises(HttpError) as forwarded_error:
        asyncio.run(repository.delete_group_file(7))
    assert forwarded_error.value.status_code == 409
    assert forwarded.row is not None


@pytest.mark.parametrize("role,status,allowed", [
    ("fet_member", "draft", True),
    ("fet_lead", "draft", True),
    ("fet_member", "submitted", False),
    ("fet_lead", "submitted", True),
])
def test_delete_file_endpoint_allows_writers_for_drafts_and_leads_for_submitted(monkeypatch, role, status, allowed):
    monkeypatch.setattr(
        delete_file_handler,
        "find_by_review_id",
        AsyncMock(return_value={"id": 1, "source": "file", "status": status}),
    )
    monkeypatch.setattr(access, "require_actor", AsyncMock(return_value={"actor": {"id": 6}, "isAdmin": False}))
    monkeypatch.setattr(access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "approved",
    }))
    monkeypatch.setattr(access, "find_assignment_roles", AsyncMock(return_value=[{"roleName": role}]))
    delete_file = AsyncMock(return_value={"id": 1, "unusedPaths": []})
    monkeypatch.setattr(delete_file_handler, "delete_group_file", delete_file)
    monkeypatch.setattr(delete_file_handler, "require_letter_stance_unlocked", AsyncMock())
    monkeypatch.setattr(delete_file_handler, "load_comprehensive_payload", AsyncMock(return_value={"record": None}))
    monkeypatch.setattr(delete_file_handler, "record_audit", AsyncMock())
    monkeypatch.setattr(form_uploads, "delete_file", AsyncMock())
    req = RequestView(params={"reviewId": "7"})
    if allowed:
        result = asyncio.run(delete_file_handler.handle_delete_comprehensive_review_file(req))
        assert result["json"]["record"] is None
        delete_file.assert_awaited_once_with(7)
    else:
        with pytest.raises(HttpError) as error:
            asyncio.run(delete_file_handler.handle_delete_comprehensive_review_file(req))
        assert error.value.status_code == 403
        delete_file.assert_not_awaited()
