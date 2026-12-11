import asyncio

import pytest

from app.errors import HttpError
from app.lib.auth import acting_context
from app.lib.auth.acting_context import save_acting_context
from app.lib.auth.sessions import create_session, get_session, update_acting_context


def faculty_identity():
    return {
        "facultyId": 12,
        "staffId": None,
        "allowedRoles": ["faculty_member", "department_chair"],
    }


def save(identity, session_id, body):
    return asyncio.run(save_acting_context(identity, session_id, body))


def test_a_person_cannot_store_someone_elses_id():
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))

    with pytest.raises(HttpError) as error:
        save(faculty_identity(), session_id, {"facultyId": 99})

    assert error.value.status_code == 403
    record = asyncio.run(get_session(session_id))
    assert record is not None
    assert "active_faculty_id" not in record


def test_missing_keys_leave_the_open_review():
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))
    identity = faculty_identity()

    asyncio.run(update_acting_context(session_id, {
        "active_role": "department_chair",
        "active_faculty_id": 12,
        "active_review_id": 7,
        "active_dossier_id": 3,
    }))
    save(identity, session_id, {"role": "faculty_member"})

    record = asyncio.run(get_session(session_id))

    assert record is not None
    assert record["active_role"] == "faculty_member"
    assert record["active_faculty_id"] == 12
    assert record["active_review_id"] == 7
    assert record["active_dossier_id"] == 3


def test_null_clears_the_open_review_and_dossier():
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))
    identity = faculty_identity()

    saved = save(identity, session_id, {
        "reviewId": None,
        "dossierId": None,
    })

    assert saved["activeReviewId"] is None
    assert saved["activeDossierId"] is None
    record = asyncio.run(get_session(session_id))
    assert record is not None
    assert "active_review_id" not in record


def test_a_bad_id_is_rejected():
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))

    with pytest.raises(HttpError) as error:
        save(faculty_identity(), session_id, {"reviewId": "nope"})

    assert error.value.status_code == 400


def patch_review(monkeypatch, review, assignment_roles=()):
    async def find_review(_review_id):
        return review

    async def find_roles(_review_id, _faculty_id):
        return list(assignment_roles)

    monkeypatch.setattr(acting_context, "find_review_form_context", find_review)
    monkeypatch.setattr(acting_context, "find_assignment_roles", find_roles)


def test_fet_member_can_open_their_assigned_review(monkeypatch):
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))
    patch_review(monkeypatch, {"candidateId": 7, "chairId": 30, "deanId": 40}, ["fet_member"])

    saved = save(faculty_identity(), session_id, {"role": "faculty_member", "reviewId": 4})

    assert saved["activeReviewId"] == 4


def test_chair_can_open_a_review_in_their_department(monkeypatch):
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))
    patch_review(monkeypatch, {"candidateId": 7, "chairId": 12, "deanId": 40})

    saved = save(faculty_identity(), session_id, {"role": "faculty_member", "reviewId": 4})

    assert saved["activeReviewId"] == 4


def test_unrelated_faculty_cannot_open_a_review(monkeypatch):
    session_id, _record = asyncio.run(create_session({"access_token": "token", "expires_in": 60}))
    patch_review(monkeypatch, {"candidateId": 7, "chairId": 30, "deanId": 40})

    with pytest.raises(HttpError) as error:
        save(faculty_identity(), session_id, {"role": "faculty_member", "reviewId": 4})

    assert error.value.status_code == 403
