import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import letter_response_handlers as handler
from app.request_view import RequestView


def request(review_id="7", doc_id="42"):
    return RequestView(params={"reviewId": review_id, "docId": doc_id}, query={}, body={})


def stub_access(monkeypatch, released):
    access = {"actor": {"id": 3}, "review": {"id": 7}, "kind": "dean", "canWrite": True}
    detach = AsyncMock(return_value=released)
    remove_file = AsyncMock()

    monkeypatch.setattr(handler, "require_letter_response_writer", AsyncMock(return_value=access))
    monkeypatch.setattr(handler, "detach_response_file", detach)
    monkeypatch.setattr(handler, "delete_file", remove_file)
    monkeypatch.setattr(handler, "load_letter_responses", AsyncMock(return_value={"responses": []}))

    return detach, remove_file


def test_removes_own_attachment_and_its_stored_file(monkeypatch):
    detach, remove_file = stub_access(monkeypatch, ["letters/notes.pdf"])

    result = asyncio.run(handler.handle_delete_letter_response_file(request()))

    assert result["status"] == 200
    detach.assert_awaited_once_with(7, 3, 42)
    remove_file.assert_awaited_once_with("letters/notes.pdf")


def test_missing_attachment_is_not_found(monkeypatch):
    _detach, remove_file = stub_access(monkeypatch, None)

    with pytest.raises(HttpError) as failure:
        asyncio.run(handler.handle_delete_letter_response_file(request()))

    assert failure.value.status_code == 404
    remove_file.assert_not_awaited()


def test_invalid_ids_are_rejected(monkeypatch):
    detach, _remove_file = stub_access(monkeypatch, [])

    with pytest.raises(HttpError) as failure:
        asyncio.run(handler.handle_delete_letter_response_file(request(doc_id="abc")))

    assert failure.value.status_code == 400
    detach.assert_not_awaited()
