import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import comprehensive_review_handlers as comprehensive_handler
from app.handlers.fet_forms import post_form_d_acknowledgment as ack_handler
from app.request_view import RequestView

SENT_REVIEW = {"id": 7, "reviewType": "tenure", "lorSentAt": "2026-10-01T18:00:00Z"}


def request(body=None):
    return RequestView(params={"reviewId": "7"}, query={}, body=body or {})


@pytest.fixture(autouse=True)
def packet_not_submitted(monkeypatch):
    monkeypatch.setattr("app.lib.fet_forms.letter_file_lock.find_packet_lock_reason", AsyncMock(return_value=None))


def test_form_d_agreement_is_refused_after_the_letter_is_sent(monkeypatch):
    save_mark = AsyncMock()
    access = {"actor": {"id": 3}, "facReviewId": 21, "review": SENT_REVIEW}

    monkeypatch.setattr(ack_handler, "require_fet_assignment", AsyncMock(return_value=access))
    monkeypatch.setattr(ack_handler, "with_transaction", save_mark)

    with pytest.raises(HttpError) as error:
        asyncio.run(ack_handler.handle_post_form_d_acknowledgment(request({"status": "agreed"})))

    assert error.value.status_code == 409
    save_mark.assert_not_awaited()


def test_form_d_reopen_is_refused_after_the_letter_is_sent(monkeypatch):
    reopen = AsyncMock()
    access = {"actor": {"id": 3}, "isAdmin": False, "review": SENT_REVIEW}

    monkeypatch.setattr(comprehensive_handler, "require_comprehensive_submitter", AsyncMock(return_value=access))
    monkeypatch.setattr(comprehensive_handler, "reopen_group_review", reopen)

    with pytest.raises(HttpError) as error:
        asyncio.run(comprehensive_handler.handle_post_comprehensive_review_reopen(request()))

    assert error.value.status_code == 409
    assert "after the letter of recommendation is sent" in str(error.value)
    reopen.assert_not_awaited()
