import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import additional_comprehensive_review_handlers as handler
from app.lib.fet_forms import form_uploads, packet_lock
from app.lib.fet_forms import review_form_access as additional_comprehensive
from app.repositories.fet_forms import comprehensive_review_repository as repository
from app.request_view import RequestView


class AdditionalStore:
    def __init__(self, status="submitted", source="file", owner_id=6, forwarded=False):
        self.row = {
            "id": 3, "review_id": 7, "kind": "additional", "owner_faculty_id": owner_id,
            "source": source, "status": status,
            "payload": {"criteria": {}} if source == "form" else None,
            "doc_id": 11 if source == "file" else None,
        }
        self.forwarded = forwarded
        self.removed_doc_ids = []

    async def transaction(self, work):
        return await work(self)

    async def query(self, sql, params):
        sql = " ".join(sql.split())
        rows = []
        if sql.startswith("SELECT fet_forward"):
            rows = [{"fet_forward": self.forwarded, "ended_early_at": None}]
        elif sql.startswith("SELECT") and "FROM comprehensive_review" in sql:
            assert "kind = 'additional'" in sql
            review_id, owner_id = params
            if self.row and self.row["review_id"] == review_id and self.row["owner_faculty_id"] == owner_id:
                rows = [dict(self.row)]
        elif sql.startswith("SELECT file_path FROM doc WHERE id"):
            rows = [{"file_path": "dissent.pdf"}]
        elif sql.startswith("SELECT file_path FROM doc"):
            rows = []
        elif sql.startswith("DELETE FROM comprehensive_review"):
            assert "status" not in sql
            row_id, owner_id = params
            if self.row and self.row["id"] == row_id and self.row["owner_faculty_id"] == owner_id:
                self.row = None
        elif sql.startswith("DELETE FROM doc"):
            self.removed_doc_ids.extend(params[0])
        elif sql.startswith("DELETE FROM dossier_doc"):
            rows = []
        else:
            raise AssertionError(f"Unexpected query: {sql}")
        return SimpleNamespace(rows=rows)


@pytest.mark.parametrize("status", ["draft", "submitted"])
@pytest.mark.parametrize("source", ["form", "file"])
def test_owner_deletes_own_additional_review_in_any_status(monkeypatch, status, source):
    store = AdditionalStore(status=status, source=source)
    monkeypatch.setattr(repository, "with_transaction", store.transaction)

    removed = asyncio.run(repository.delete_own_additional_review(7, 6))

    assert removed["id"] == 3
    assert store.row is None
    if source == "file":
        assert store.removed_doc_ids == [11]
        assert removed["unusedPaths"] == ["dissent.pdf"]
    else:
        assert removed["unusedPaths"] == []


def test_member_cannot_delete_another_members_additional_review(monkeypatch):
    store = AdditionalStore(owner_id=8)
    monkeypatch.setattr(repository, "with_transaction", store.transaction)

    assert asyncio.run(repository.delete_own_additional_review(7, 6)) is None
    assert store.row is not None
    assert store.removed_doc_ids == []


def test_delete_additional_review_is_blocked_after_packet_submitted(monkeypatch):
    store = AdditionalStore(forwarded=True)
    monkeypatch.setattr(repository, "with_transaction", store.transaction)

    with pytest.raises(HttpError) as error:
        asyncio.run(repository.delete_own_additional_review(7, 6))

    assert error.value.status_code == 409
    assert store.row is not None


def _stub_handler(monkeypatch, is_forwarded, removed):
    access = {"actor": {"id": 6}, "review": {}}
    monkeypatch.setattr(additional_comprehensive, "require_fet_assignment", AsyncMock(return_value=access))
    reason = "packet" if is_forwarded else None
    monkeypatch.setattr(packet_lock, "find_packet_lock_reason", AsyncMock(return_value=reason))
    delete_review = AsyncMock(return_value=removed)
    monkeypatch.setattr(handler, "delete_own_additional_review", delete_review)
    monkeypatch.setattr(handler, "load_comprehensive_payload", AsyncMock(return_value={"additionalReviews": []}))
    record_audit = AsyncMock()
    monkeypatch.setattr(handler, "record_audit", record_audit)
    delete_file = AsyncMock()
    monkeypatch.setattr(form_uploads, "delete_file", delete_file)
    return delete_review, delete_file, record_audit


def test_delete_endpoint_removes_submitted_review_and_its_file(monkeypatch):
    delete_review, delete_file, record_audit = _stub_handler(
        monkeypatch, False, {"id": 3, "unusedPaths": ["dissent.pdf"]},
    )

    result = asyncio.run(handler.handle_delete_additional_comprehensive_review(RequestView(params={"reviewId": "7"})))

    assert result["json"] == {"additionalReviews": []}
    delete_review.assert_awaited_once_with(7, 6)
    delete_file.assert_awaited_once_with("dissent.pdf")
    record_audit.assert_awaited_once()


def test_delete_endpoint_returns_404_when_member_has_no_own_review(monkeypatch):
    _stub_handler(monkeypatch, False, None)

    with pytest.raises(HttpError) as error:
        asyncio.run(handler.handle_delete_additional_comprehensive_review(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 404
    assert str(error.value) == "Additional comprehensive review not found"


def test_delete_endpoint_rejects_after_packet_submitted(monkeypatch):
    delete_review, _, _ = _stub_handler(monkeypatch, True, {"id": 3, "unusedPaths": []})

    with pytest.raises(HttpError) as error:
        asyncio.run(handler.handle_delete_additional_comprehensive_review(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 409
    delete_review.assert_not_awaited()
