import asyncio
from unittest.mock import AsyncMock

from app.handlers.fet_forms import comprehensive_review_handlers as comprehensive
from app.handlers.fet_forms import observation_handlers as observations
from app.handlers.fet_forms import recommendation_letter_handlers as letter
from app.request_view import RequestView

CANDIDATE = {"facultyId": 42, "allowedRoles": ["faculty_member"], "activeRole": "faculty_member"}
FET_MEMBER = {"facultyId": 3, "allowedRoles": ["faculty_member"], "activeRole": "faculty_member"}
CHAIR = {"facultyId": 8, "allowedRoles": ["department_chair"], "activeRole": "department_chair"}
DEAN = {"facultyId": 9, "allowedRoles": ["division_dean"], "activeRole": "division_dean"}
ATC = {"staffId": 4, "allowedRoles": ["atc"], "activeRole": "atc"}


def review(is_released=False):
    return {
        "id": 7,
        "candidateId": 42,
        "lorSentAt": "2026-12-01T00:00:00Z" if is_released else None,
        "lorSentCandidate": is_released,
        "lorSentChair": is_released,
        "lorSentDean": is_released,
    }


def request(identity):
    return RequestView(params={"reviewId": "7"}, query={}, body={}, identity=identity)


def observation_row(row_id, status):
    return {"id": row_id, "status": status, "source": "form", "payload": {}}


def get_observations(monkeypatch, identity):
    rows = [observation_row(1, "draft"), observation_row(2, "submitted")]
    monkeypatch.setattr(observations, "require_review_reader", AsyncMock(return_value=review()))
    monkeypatch.setattr(observations, "find_by_review_id", AsyncMock(return_value=rows))
    monkeypatch.setattr(observations, "review_form_permissions", AsyncMock(return_value={}))

    result = asyncio.run(observations.handle_get_review_observations(request(identity)))

    return [item["id"] for item in result["json"]["observations"]]


def test_candidate_does_not_get_draft_observations(monkeypatch):
    assert get_observations(monkeypatch, CANDIDATE) == [2]


def test_fet_member_still_gets_draft_observations(monkeypatch):
    assert get_observations(monkeypatch, FET_MEMBER) == [1, 2]


COMPREHENSIVE_PAYLOAD = {
    "record": {"status": "draft"},
    "acknowledgments": [{"facultyId": "3", "status": "agreed"}],
    "additionalReviews": [{"id": 5, "status": "submitted"}, {"id": 6, "status": "draft"}],
}


def get_comprehensive(monkeypatch, identity, is_released=False):
    monkeypatch.setattr(comprehensive, "require_review_reader", AsyncMock(return_value=review(is_released)))
    monkeypatch.setattr(comprehensive, "load_comprehensive_payload", AsyncMock(return_value=COMPREHENSIVE_PAYLOAD))

    return asyncio.run(comprehensive.handle_get_comprehensive_review(request(identity)))["json"]


def test_candidate_does_not_get_the_draft_comprehensive_review(monkeypatch):
    payload = get_comprehensive(monkeypatch, CANDIDATE)

    assert payload["record"] is None
    assert payload["additionalReviews"] == []
    assert payload["acknowledgments"] == COMPREHENSIVE_PAYLOAD["acknowledgments"]


def test_candidate_gets_submitted_dissenting_review_after_release(monkeypatch):
    payload = get_comprehensive(monkeypatch, CANDIDATE, is_released=True)

    assert [item["id"] for item in payload["additionalReviews"]] == [5]


def test_fet_member_still_gets_the_draft_comprehensive_review(monkeypatch):
    assert get_comprehensive(monkeypatch, FET_MEMBER) == COMPREHENSIVE_PAYLOAD


LETTER_PAYLOAD = {
    "id": 9,
    "docId": 50,
    "name": "Letter.pdf",
    "agreements": [{"facultyId": "3", "status": "disagreed"}],
    "dissentLetters": [{"docId": 51}],
}


def get_letter(monkeypatch, identity, is_released=False):
    monkeypatch.setattr(letter, "require_review_reader", AsyncMock(return_value=review(is_released)))
    monkeypatch.setattr(letter, "load_letter_payload", AsyncMock(return_value=LETTER_PAYLOAD))

    return asyncio.run(letter.handle_get_recommendation_letter(request(identity)))["json"]


def test_candidate_does_not_get_an_unreleased_letter_or_dissent(monkeypatch):
    payload = get_letter(monkeypatch, CANDIDATE)

    assert payload["docId"] is None
    assert payload["dissentLetters"] == []


def test_candidate_sees_each_members_vote(monkeypatch):
    assert get_letter(monkeypatch, CANDIDATE)["agreements"] == LETTER_PAYLOAD["agreements"]


def test_candidate_gets_the_released_letter_and_submitted_dissent(monkeypatch):
    assert get_letter(monkeypatch, CANDIDATE, is_released=True) == LETTER_PAYLOAD


def test_fet_member_gets_the_unreleased_letter(monkeypatch):
    assert get_letter(monkeypatch, FET_MEMBER) == LETTER_PAYLOAD


def test_chair_dean_and_atc_do_not_get_draft_observations(monkeypatch):
    for identity in (CHAIR, DEAN, ATC):
        assert get_observations(monkeypatch, identity) == [2]


def test_chair_dean_and_atc_do_not_get_draft_comprehensive_work(monkeypatch):
    for identity in (CHAIR, DEAN, ATC):
        payload = get_comprehensive(monkeypatch, identity)

        assert payload["record"] is None
        assert payload["additionalReviews"] == []


def test_chair_gets_submitted_additional_review_once_the_letter_is_sent(monkeypatch):
    payload = get_comprehensive(monkeypatch, CHAIR, is_released=True)

    assert [item["id"] for item in payload["additionalReviews"]] == [5]


def test_chair_dean_and_atc_do_not_get_an_unsent_letter_or_dissent(monkeypatch):
    for identity in (CHAIR, DEAN, ATC):
        payload = get_letter(monkeypatch, identity)

        assert payload["docId"] is None
        assert payload["dissentLetters"] == []
        assert payload["agreements"] == LETTER_PAYLOAD["agreements"]


def test_chair_dean_and_atc_get_the_sent_letter_and_dissent(monkeypatch):
    for identity in (CHAIR, DEAN, ATC):
        assert get_letter(monkeypatch, identity, is_released=True) == LETTER_PAYLOAD


def test_dean_does_not_get_a_letter_sent_only_to_the_candidate(monkeypatch):
    sent_to_candidate = {**review(), "lorSentAt": "2026-12-01T00:00:00Z", "lorSentCandidate": True}
    monkeypatch.setattr(letter, "require_review_reader", AsyncMock(return_value=sent_to_candidate))
    monkeypatch.setattr(letter, "load_letter_payload", AsyncMock(return_value=LETTER_PAYLOAD))

    payload = asyncio.run(letter.handle_get_recommendation_letter(request(DEAN)))["json"]

    assert payload["docId"] is None
