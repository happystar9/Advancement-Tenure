import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_forms import review_form_permissions as permissions
from app.request_view import RequestView

REQUEST = RequestView(params={"reviewId": "7"})
ACTOR = {"id": 3, "roleName": "fet_member"}
LEAD = [{"id": 11, "roleName": "fet_lead"}]
MEMBER = [{"id": 12, "roleName": "fet_member"}]


def flags(review_type="tenure", is_admin=False, roles=(), is_closed=False, actor=None, is_cleared=True):
    return permissions.form_permissions(
        review_type, is_admin, actor or ACTOR, list(roles), is_closed, is_cleared,
    )


def test_the_fet_lead_may_write_and_submit_every_form():
    assert flags(roles=LEAD) == {
        "canWriteComprehensive": True,
        "canSubmitComprehensive": True,
        "canWriteAdditionalComprehensive": True,
        "canWriteObservation": True,
        "canWriteLetter": True,
    }


def test_a_member_writes_but_does_not_submit_or_upload_the_letter():
    result = flags(roles=MEMBER)

    assert result["canWriteComprehensive"] is True
    assert result["canSubmitComprehensive"] is False
    assert result["canWriteObservation"] is True
    assert result["canWriteLetter"] is False


@pytest.mark.parametrize("review_type", ["advancement_and_tenure", "advancement_to_tenure", "annual"])
def test_types_outside_the_fet_list_close_the_comprehensive_review(review_type):
    result = flags(review_type=review_type, roles=LEAD)

    assert result["canWriteComprehensive"] is False
    assert result["canSubmitComprehensive"] is False


def test_an_admin_without_an_assignment_writes_the_review_and_letter_but_not_observations():
    result = flags(review_type="annual", is_admin=True)

    assert result["canWriteComprehensive"] is True
    assert result["canSubmitComprehensive"] is True
    assert result["canWriteLetter"] is True
    assert result["canWriteObservation"] is False
    assert result["canWriteAdditionalComprehensive"] is False


def test_additional_reviews_and_observations_close_with_the_packet():
    closed = flags(roles=MEMBER, is_closed=True)

    assert closed["canWriteAdditionalComprehensive"] is False
    assert closed["canWriteObservation"] is False


def test_a_chair_with_no_fet_assignment_may_not_write():
    result = flags(roles=[], actor={"id": 3, "roleName": "department_chair", "officeName": "department_chair"})

    assert not any(result.values())


def _stub(monkeypatch, review, roles, actor_error=None):
    find_roles = AsyncMock(return_value=roles)
    monkeypatch.setattr(permissions, "find_review_form_context", AsyncMock(return_value=review))
    monkeypatch.setattr(permissions, "find_assignment_roles", find_roles)
    monkeypatch.setattr(permissions, "is_packet_closed", AsyncMock(return_value=False))
    actor = AsyncMock(side_effect=actor_error) if actor_error else AsyncMock(
        return_value={"actor": ACTOR, "isAdmin": False},
    )
    monkeypatch.setattr(permissions, "require_actor", actor)

    return find_roles


def test_a_member_loses_write_flags_before_academic_affairs_approves():
    result = flags(roles=LEAD, is_cleared=False)

    assert not any(result.values())


def test_an_admin_keeps_write_flags_before_academic_affairs_approves():
    result = flags(is_admin=True, roles=LEAD, is_cleared=False)

    assert result["canWriteLetter"] is True
    assert result["canWriteObservation"] is True


def test_review_permissions_read_the_viewer_assignment(monkeypatch):
    find_roles = _stub(monkeypatch, {"reviewType": "interim", "aaStatus": "approved"}, LEAD)

    result = asyncio.run(permissions.review_form_permissions(REQUEST, 7))

    assert result["canSubmitComprehensive"] is True
    assert result["isFetComprehensive"] is True
    find_roles.assert_awaited_once_with(7, 3)


def test_review_permissions_hide_writes_until_academic_affairs_approves(monkeypatch):
    _stub(monkeypatch, {"reviewType": "tenure", "aaStatus": "pending"}, LEAD)

    result = asyncio.run(permissions.review_form_permissions(REQUEST, 7))

    assert result["isFetComprehensive"] is True
    assert result["canWriteComprehensive"] is False
    assert result["canSubmitComprehensive"] is False
    assert result["canWriteObservation"] is False
    assert result["canWriteLetter"] is False
    assert result["canWriteAdditionalComprehensive"] is False


def test_a_viewer_with_no_faculty_record_may_only_read(monkeypatch):
    _stub(monkeypatch, {"reviewType": "annual"}, LEAD, HttpError(400, "Faculty is required"))

    result = asyncio.run(permissions.review_form_permissions(REQUEST, 7))

    assert result == {**permissions.DENIED, "isFetComprehensive": False}
