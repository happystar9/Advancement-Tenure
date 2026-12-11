import asyncio
from unittest.mock import AsyncMock

from app.repositories.fet_forms import (
    letter_response_repository as letter_response_payload,
)
from app.repositories.fet_teams import fet_review_repository

SEMESTERS = [
    {"academic_year": 2026, "term": "fall", "starts_on": "2026-08-17", "ends_on": "2026-12-15"},
    {"academic_year": 2026, "term": "spring", "starts_on": "2027-01-11", "ends_on": "2027-05-15"},
]


def test_assigned_reviews_use_the_banner_calendar(monkeypatch):
    review = {
        "id": 7, "faculty_id": 50, "first_name": "Test", "last_name": "Faculty",
        "department": "Biology", "division": "STEM", "rank": "Assistant Professor",
        "review_type": "advancement", "target_rank": "Associate Professor",
        "date_started": "2026-09-08", "date_due": "2026-12-04", "lor_sent_at": None,
        "created_at": "2026-09-08T18:00:00Z", "updated_at": "2026-09-08T18:00:00Z",
        "observation_count": 0, "chair_name": None, "has_letter": False,
        "letter_author": None, "has_all_agreed": False, "has_letter_sent": False,
        "has_response": False, "at_forward": False, "fet_forward": False,
        "fet_forward_changed_at": None,
    }
    roster = [{
        "review_id": 7, "id": 42, "first_name": "Thomas", "last_name": "Barnes",
        "department": "Biology", "division": "STEM", "tenure_status": "Tenured",
        "rank": "Associate Professor", "role_name": "fet_lead", "dossier_reviewed_at": None,
    }]
    monkeypatch.setattr(fet_review_repository, "find_fet_reviews", AsyncMock(return_value=[review]))
    monkeypatch.setattr(fet_review_repository, "find_fet_roster", AsyncMock(return_value=roster))
    monkeypatch.setattr(fet_review_repository, "load_academic_semesters", AsyncMock(return_value=SEMESTERS))

    teams = asyncio.run(fet_review_repository.find_fet_teams(None))
    assert len(teams) == 1
    assert teams[0]["reviewId"] == 7
    assert teams[0]["reviewFor"] == "Advancement"
    assert teams[0]["reviewTypeLabel"] == "Advancement to Associate Professor"
    assert teams[0]["targetRank"] == "Associate Professor"
    assert teams[0]["roster"][0]["name"] == "Thomas Barnes"
    assert teams[0]["roster"][0]["role"] == "Lead"
    assert teams[0]["deadlines"]["dossierDue"] == "2026-08-28"
    assert teams[0]["deadlines"]["letterDue"] == "2026-10-09"
    assert teams[0]["deadlines"]["packetDue"] == "2026-12-04"


def test_response_workspace_uses_week_ten_instead_of_the_old_seeded_send_date(monkeypatch):
    monkeypatch.setattr(letter_response_payload, "find_responses_by_review_id", AsyncMock(return_value=[]))
    monkeypatch.setattr(letter_response_payload, "find_own_response", AsyncMock(return_value=None))
    monkeypatch.setattr(letter_response_payload, "find_own_previous_responses", AsyncMock(return_value=[]))
    monkeypatch.setattr(letter_response_payload, "find_packet_lock_reason", AsyncMock(return_value=None))
    monkeypatch.setattr(letter_response_payload, "load_academic_semesters", AsyncMock(return_value=SEMESTERS))
    payload = asyncio.run(letter_response_payload.load_letter_responses(
        review={
            "id": 7, "reviewType": "tenure", "dateStarted": "2026-09-01", "dateDue": "2027-04-30",
            "lorSentAt": "2026-09-20T18:00:00Z",
        },
        viewer_kind="candidate", can_write=True, actor_id=50,
    ))
    assert payload["dueAt"] == "2027-03-19"


def _load_responses(monkeypatch, review, mine=None, packet_lock_reason=None, rows=None):
    live_rows = rows if rows is not None else ([mine] if mine else [])
    monkeypatch.setattr(letter_response_payload, "find_responses_by_review_id", AsyncMock(return_value=live_rows))
    monkeypatch.setattr(letter_response_payload, "find_own_response", AsyncMock(return_value=mine))
    monkeypatch.setattr(letter_response_payload, "find_own_previous_responses", AsyncMock(return_value=[]))
    monkeypatch.setattr(letter_response_payload, "find_packet_lock_reason", AsyncMock(return_value=packet_lock_reason))
    monkeypatch.setattr(letter_response_payload, "load_academic_semesters", AsyncMock(return_value=[]))

    return asyncio.run(letter_response_payload.load_letter_responses(
        review=review, viewer_kind="candidate", can_write=True, actor_id=50,
    ))


def test_response_due_is_overdue_until_answered_forwarded_or_settled(monkeypatch):
    review = {"id": 7, "reviewType": "tenure", "lorSentAt": "2020-01-01T18:00:00Z"}
    mine = {"id": 1, "is_submitted": True, "created_by_faculty_id": 50}

    assert _load_responses(monkeypatch, review)["isDueOverdue"] is True
    assert _load_responses(monkeypatch, review, mine=mine)["isDueOverdue"] is False
    assert _load_responses(monkeypatch, review, packet_lock_reason="packet")["isDueOverdue"] is False
    draft = {"id": 2, "is_submitted": False, "created_by_faculty_id": 50}
    draft_over_submitted = _load_responses(monkeypatch, review, mine=draft, rows=[draft, mine])
    assert draft_over_submitted["isDueOverdue"] is False
    assert draft_over_submitted["hasSubmitted"] is True
    assert _load_responses(
        monkeypatch, {**review, "decision": {"endedEarlyAt": "2020-01-05"}},
    )["isDueOverdue"] is False
