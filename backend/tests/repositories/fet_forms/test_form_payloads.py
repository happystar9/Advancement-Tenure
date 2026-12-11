import asyncio
from unittest.mock import AsyncMock

from app.repositories.fet_forms import form_payloads
from app.request_view import RequestView

REQUEST = RequestView(params={"reviewId": "7"})


def test_comprehensive_payload_reads_the_comprehensive_review(monkeypatch):
    comprehensive = AsyncMock(return_value=None)
    letter = AsyncMock(return_value=None)
    monkeypatch.setattr(form_payloads, "find_comprehensive_by_review_id", comprehensive)
    monkeypatch.setattr(form_payloads, "find_letter_by_review_id", letter)
    monkeypatch.setattr(form_payloads, "find_additional_by_review_id", AsyncMock(return_value=[]))
    monkeypatch.setattr(form_payloads, "find_form_d_acknowledgments", AsyncMock(return_value=[]))
    monkeypatch.setattr(form_payloads, "find_letter_share", AsyncMock(return_value={"lor_sent_at": "2026-10-01"}))
    monkeypatch.setattr(form_payloads, "to_comprehensive_payload", lambda *args: {"record": None})
    permissions = AsyncMock(return_value={"canWriteComprehensive": True})
    monkeypatch.setattr(form_payloads, "review_form_permissions", permissions)

    assert asyncio.run(form_payloads.load_comprehensive_payload(REQUEST, 7)) == {
        "record": None,
        "isLetterSent": True,
        "canWriteComprehensive": True,
    }
    comprehensive.assert_awaited_once_with(7)
    permissions.assert_awaited_once_with(REQUEST, 7)
    letter.assert_not_awaited()


def test_comprehensive_payload_is_not_sent_before_the_letter_goes_out(monkeypatch):
    monkeypatch.setattr(form_payloads, "find_comprehensive_by_review_id", AsyncMock(return_value=None))
    monkeypatch.setattr(form_payloads, "find_additional_by_review_id", AsyncMock(return_value=[]))
    monkeypatch.setattr(form_payloads, "find_form_d_acknowledgments", AsyncMock(return_value=[]))
    monkeypatch.setattr(form_payloads, "find_letter_share", AsyncMock(return_value={"lor_sent_at": None}))
    monkeypatch.setattr(form_payloads, "to_comprehensive_payload", lambda *args: {"record": None})
    monkeypatch.setattr(form_payloads, "review_form_permissions", AsyncMock(return_value={}))

    assert asyncio.run(form_payloads.load_comprehensive_payload(REQUEST, 7))["isLetterSent"] is False
