import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import recommendation_letter_handlers as handler
from app.request_view import RequestView

ACCESS = {"actor": {"id": 3}, "facReviewId": 21, "review": {"id": 7, "lorSentAt": "2026-10-01T18:00:00Z"}}


def request():
    return RequestView(params={"reviewId": "7"}, query={}, body={"status": "agreed"})


def test_agreement_is_refused_after_the_letter_is_sent(monkeypatch):
    save_mark = AsyncMock()

    monkeypatch.setattr(handler, "require_fet_assignment", AsyncMock(return_value=ACCESS))
    monkeypatch.setattr("app.lib.fet_forms.letter_file_lock.find_packet_lock_reason", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_by_review_id", AsyncMock(return_value={"id": 1}))
    monkeypatch.setattr(handler, "save_letter_mark", save_mark)

    with pytest.raises(HttpError) as error:
        asyncio.run(handler.handle_post_letter_agreement(request()))

    assert error.value.status_code == 409
    save_mark.assert_not_awaited()


def test_agreement_queues_its_emails_in_the_same_transaction_as_the_mark(monkeypatch):
    open_access = {**ACCESS, "review": {"id": 7, "lorSentAt": None}}
    client = object()
    steps = []
    notify = AsyncMock(side_effect=lambda *args: steps.append("emails"))

    async def run_transaction(callback):
        steps.append("begin")
        await callback(client)
        steps.append("commit")

    monkeypatch.setattr(handler, "require_fet_assignment", AsyncMock(return_value=open_access))
    monkeypatch.setattr("app.lib.fet_forms.letter_file_lock.find_packet_lock_reason", AsyncMock(return_value=None))
    monkeypatch.setattr(handler, "find_by_review_id", AsyncMock(return_value={"id": 1}))
    monkeypatch.setattr(handler, "with_transaction", run_transaction)
    monkeypatch.setattr(handler, "save_letter_mark", AsyncMock(side_effect=lambda *args, **kwargs: steps.append("mark")))
    monkeypatch.setattr(handler, "load_letter_payload", AsyncMock(return_value={"letter": None}))
    monkeypatch.setattr(handler, "notify_letter_marked", notify)

    result = asyncio.run(handler.handle_post_letter_agreement(request()))

    assert result["status"] == 200
    assert steps == ["begin", "mark", "emails", "commit"]
    notify.assert_awaited_once_with(client, 7, 21, "agreed")
