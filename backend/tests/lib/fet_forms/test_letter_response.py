import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_forms import letter_response
from app.lib.fet_forms.letter_response import (
    can_view_response,
    can_write_letter_response,
    letter_response_kind,
    parse_response_content,
    response_due_at,
    to_letter_responses_payload,
)

review = {
    "candidateId": 2,
    "candidateDepartment": "Mathematics",
    "candidateDivision": "STEM",
    "lorSentCandidate": True,
    "lorSentChair": True,
    "lorSentDean": False,
}


def test_response_due_at_is_14_days_after_the_letter_is_sent():
    assert response_due_at("2026-09-18T18:00:00.000Z") == "2026-10-02T18:00:00.000Z"
    assert response_due_at(None) is None


def test_letter_response_kind_uses_the_login_role_and_the_candidate_office():
    assert letter_response_kind("faculty_member", {"id": 2}, review) == "candidate"
    assert (
        letter_response_kind(
            "department_chair",
            {"id": 102, "department": "Mathematics"},
            review,
        )
        == "chair"
    )
    assert (
        letter_response_kind(
            "division_dean",
            {"id": 104, "division": "STEM"},
            review,
        )
        == "dean"
    )
    assert (
        letter_response_kind(
            "department_chair",
            {"id": 58, "department": "Psychology"},
            review,
        )
        is None
    )


def test_can_write_letter_response_requires_the_letter_to_have_been_sent_to_that_role():
    assert can_write_letter_response("candidate", review) is True
    assert can_write_letter_response("chair", review) is True
    assert can_write_letter_response("dean", review) is False
    assert can_write_letter_response("admin", review) is True


def test_can_write_letter_response_is_closed_once_the_packet_is_submitted():
    assert can_write_letter_response("candidate", review, True) is False
    assert can_write_letter_response("chair", review, True) is False
    assert can_write_letter_response("admin", review, True) is False


def test_response_writer_is_rejected_after_the_packet_is_submitted(monkeypatch):
    access = {
        "review": review, "kind": "candidate", "packetLockReason": "packet", "canWrite": False,
    }
    monkeypatch.setattr(letter_response, "require_letter_response_access", AsyncMock(return_value=access))

    with pytest.raises(HttpError) as failure:
        asyncio.run(letter_response.require_letter_response_writer(None, 7))

    assert failure.value.status_code == 409


def test_payload_reports_why_responses_are_closed():
    payload = to_letter_responses_payload(
        review={"id": 7}, viewer_kind="candidate", can_write=False, responses=[], mine=None, packet_lock_reason="ended",
    )

    assert payload["packetLockReason"] == "ended"


def test_can_view_response_shares_submitted_replies_with_review_roles():
    assert can_view_response("fet", "candidate", False, True) is True
    assert can_view_response("fet", "dean", False, False) is False
    assert can_view_response("chair", "candidate", False, True) is True
    assert can_view_response("chair", "dean", False, True) is True
    assert can_view_response("candidate", "chair", False, True) is True
    assert can_view_response("candidate", "dean", False, True) is True
    assert can_view_response("dean", "chair", False, True) is True


def test_parse_response_content_rejects_a_response_that_is_too_long():
    assert parse_response_content("  hello  ") == "  hello  "

    with pytest.raises(HttpError) as exc_info:
        parse_response_content("x" * 20001)

    assert exc_info.value.status_code == 400


def letter_responses_payload_for(review):
    return to_letter_responses_payload(
        review=review, viewer_kind="admin", can_write=False, responses=[], mine=None,
    )


def test_letter_responses_payload_names_the_candidate_chair_and_dean():
    payload = letter_responses_payload_for(
        {"candidateName": "Ada Lovelace", "chairName": "Alan Turing", "deanName": "Grace Hopper"},
    )

    assert payload["people"] == {"candidate": "Ada Lovelace", "chair": "Alan Turing", "dean": "Grace Hopper"}


def test_letter_responses_payload_uses_none_when_no_chair_or_dean_is_assigned():
    payload = letter_responses_payload_for({"candidateName": "Ada Lovelace", "chairName": "", "deanName": "   "})

    assert payload["people"] == {"candidate": "Ada Lovelace", "chair": None, "dean": None}
