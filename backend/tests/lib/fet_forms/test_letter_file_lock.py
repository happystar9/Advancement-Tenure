import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_forms import letter_file_lock
from app.lib.fet_forms.letter_file_lock import (
    all_feedback_received,
    require_letter_stance_unlocked,
    required_feedback_roles,
    submitted_feedback_roles,
)

REVIEW = {
    "candidateId": 2,
    "chairId": 102,
    "deanId": 104,
    "lorSentAt": "2026-10-01T18:00:00.000Z",
    "lorSentCandidate": True,
    "lorSentChair": True,
    "lorSentDean": True,
}


def test_required_feedback_roles_follow_who_was_sent_the_letter():
    assert required_feedback_roles(None) == set()
    assert required_feedback_roles({**REVIEW, "lorSentDean": False}) == {
        "candidate",
        "chair",
    }
    assert required_feedback_roles({**REVIEW, "chairId": None}) == {
        "candidate",
        "dean",
    }
    assert required_feedback_roles({**REVIEW, "lorSentAt": None}) == {
        "candidate",
        "chair",
        "dean",
    }


def test_all_feedback_received_needs_submitted_replies_from_each_sent_role():
    authors = [
        {"created_by_faculty_id": 2},
        {"created_by_faculty_id": 102},
        {"created_by_faculty_id": 104},
    ]

    assert submitted_feedback_roles(REVIEW, authors) == {"candidate", "chair", "dean"}
    assert all_feedback_received(REVIEW, authors) is True
    assert all_feedback_received(REVIEW, authors[:2]) is False
    assert all_feedback_received(REVIEW, []) is False
    assert all_feedback_received(None, authors) is False
    assert all_feedback_received({**REVIEW, "lorSentCandidate": False}, []) is False
    assert (
        all_feedback_received(
            {**REVIEW, "lorSentDean": False},
            [{"created_by_faculty_id": 2}, {"created_by_faculty_id": 102}],
        )
        is True
    )


def stance_error(monkeypatch, review, packet_reason=None):
    monkeypatch.setattr(letter_file_lock, "find_packet_lock_reason", AsyncMock(return_value=packet_reason))

    with pytest.raises(HttpError) as error:
        asyncio.run(require_letter_stance_unlocked(review, "agreement"))

    return error.value


def test_stance_is_open_before_the_letter_is_sent(monkeypatch):
    monkeypatch.setattr(letter_file_lock, "find_packet_lock_reason", AsyncMock(return_value=None))

    asyncio.run(require_letter_stance_unlocked({**REVIEW, "lorSentAt": None}, "agreement"))
    asyncio.run(require_letter_stance_unlocked({**REVIEW, "lorSentAt": None}, "dissent"))


def test_stance_locks_once_the_letter_is_sent_even_after_all_feedback(monkeypatch):
    error = stance_error(monkeypatch, REVIEW)

    assert error.status_code == 409
    assert "after the letter of recommendation is sent" in str(error)


def test_stance_locks_after_the_packet_is_submitted(monkeypatch):
    error = stance_error(monkeypatch, {**REVIEW, "lorSentAt": None}, packet_reason="packet")

    assert error.status_code == 409
    assert "after the FET packet is submitted" in str(error)


def test_stance_locks_after_the_review_is_ended_early(monkeypatch):
    error = stance_error(monkeypatch, {**REVIEW, "lorSentAt": None}, packet_reason="ended")

    assert error.status_code == 409
    assert str(error) == "Cannot agree or disagree after the review was ended early"


def test_letter_files_lock_after_the_review_is_ended_early(monkeypatch):
    monkeypatch.setattr(letter_file_lock, "find_packet_lock_reason", AsyncMock(return_value="ended"))

    with pytest.raises(HttpError) as error:
        asyncio.run(letter_file_lock.require_letter_files_unlocked({**REVIEW, "lorSentAt": None}, "letter"))

    assert error.value.status_code == 409
    assert "after the review was ended early" in str(error.value)
