import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.people import advancement_preference_handlers
from app.lib.people import advancement_preference
from app.request_view import RequestView


def request(faculty_id="12", viewer_id="12", role="faculty_member", body=None):
    return RequestView(
        params={"facultyId": faculty_id},
        identity={
            "facultyId": int(viewer_id),
            "staffId": None,
            "allowedRoles": [role],
            "activeRole": role,
        },
        body=body,
    )


@pytest.fixture
def faculty(monkeypatch):
    monkeypatch.setattr(advancement_preference, "find_faculty_by_id", AsyncMock(return_value={"id": 12}))
    record_audit = AsyncMock()
    monkeypatch.setattr(advancement_preference_handlers, "record_audit", record_audit)

    return record_audit


@pytest.mark.parametrize("viewer_id,role", [("13", "faculty_member"), ("12", "division_dean"), ("12", "admin")])
def test_other_people_cannot_choose_for_faculty(faculty, viewer_id, role):
    with pytest.raises(HttpError) as error:
        asyncio.run(advancement_preference_handlers.handle_put_advancement_preference(
            request(viewer_id=viewer_id, role=role, body={"wantsAdvancement": True}),
        ))
    assert error.value.status_code == 403


@pytest.mark.parametrize("body", [None, {}, {"wantsAdvancement": "true"}, {"wantsAdvancement": 1}, {"wantsAdvancement": None}])
def test_preference_requires_an_explicit_boolean(faculty, body):
    with pytest.raises(HttpError) as error:
        asyncio.run(advancement_preference_handlers.handle_put_advancement_preference(request(body=body)))
    assert error.value.status_code == 400


@pytest.mark.parametrize("wants_advancement", [True, False])
def test_faculty_choice_is_saved_and_audited(faculty, monkeypatch, wants_advancement):
    preference = {"facultyId": 12, "wantsAdvancement": wants_advancement}
    save = AsyncMock(return_value=preference)
    monkeypatch.setattr(advancement_preference_handlers, "save_advancement_preference", save)

    result = asyncio.run(advancement_preference_handlers.handle_put_advancement_preference(
        request(body={"wantsAdvancement": wants_advancement}),
    ))

    assert result == {"status": 200, "json": preference}
    save.assert_awaited_once_with(12, wants_advancement)
    audit_call = faculty.await_args
    assert audit_call is not None
    assert audit_call.args[1]["details"] == {"wantsAdvancement": wants_advancement}


def test_saved_preference_can_be_loaded_after_returning_to_dossier(faculty, monkeypatch):
    preference = {"facultyId": 12, "wantsAdvancement": True, "isInReview": False}
    monkeypatch.setattr(advancement_preference_handlers, "find_advancement_preference", AsyncMock(return_value=preference))
    result = asyncio.run(advancement_preference_handlers.handle_get_advancement_preference(request()))
    assert result["json"] == preference


def test_invalid_faculty_id_is_rejected(faculty):
    with pytest.raises(HttpError) as error:
        asyncio.run(advancement_preference_handlers.handle_get_advancement_preference(request(faculty_id="invalid")))
    assert error.value.status_code == 400
