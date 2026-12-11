import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_forms import review_form_access
from app.lib.fet_forms.review_form_access import (
    allows_comprehensive_submit,
    allows_comprehensive_write,
    allows_recommendation_letter_write,
    assignment_role_names,
)


def test_allows_comprehensive_write_lets_fet_members_edit_advancement_and_tenure_form_d():
    assert allows_comprehensive_write("advancement", ["fet_member"]) is True
    assert allows_comprehensive_write("tenure", ["fet_lead"]) is True
    assert allows_comprehensive_write("interim", ["fet_lead"]) is True
    assert allows_comprehensive_write("advancement_+_interim", ["fet_lead"]) is True
    assert allows_comprehensive_write("advancement", ["department_chair"]) is False


def test_allows_comprehensive_submit_lets_only_the_fet_lead_submit_form_d():
    assert allows_comprehensive_submit("advancement", ["fet_member"]) is False
    assert allows_comprehensive_submit("tenure", ["fet_lead"]) is True


def test_no_one_can_write_or_submit_an_annual_review():
    for roles in (["department_chair"], ["division_dean"], ["fet_lead"]):
        assert allows_comprehensive_write("annual", roles) is False
        assert allows_comprehensive_submit("annual", roles) is False


def test_allows_recommendation_letter_write_lets_only_the_fet_lead_upload_the_letter():
    assert allows_recommendation_letter_write(["fet_lead"]) is True
    assert allows_recommendation_letter_write(["fet_member"]) is False
    assert allows_recommendation_letter_write(["fet_member", "department_chair"]) is False
    assert allows_recommendation_letter_write(["fet_lead", "fet_member"]) is True


def test_assignment_role_names_includes_current_office_capacity():
    actor = {
        "roleName": "division_dean",
        "officeName": "division_dean",
    }
    roles = [{"roleName": "faculty_member"}]

    assert assignment_role_names(actor, roles) == ["faculty_member", "division_dean"]
    assert assignment_role_names(
        {"roleName": "faculty_member", "officeName": "division_dean"},
        roles,
    ) == ["faculty_member"]


@pytest.mark.parametrize("acting_role", ["fet_lead", "fet_member"])
@pytest.mark.parametrize("guard", [
    review_form_access.require_recommendation_letter_writer,
    review_form_access.require_comprehensive_submitter,
])
def test_lead_permissions_are_scoped_to_the_selected_review(monkeypatch, acting_role, guard):
    monkeypatch.setattr(review_form_access, "require_actor", AsyncMock(return_value={
        "actor": {"id": 42, "roleName": acting_role}, "isAdmin": False,
    }))
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "approved",
    }))
    assignments = AsyncMock(side_effect=lambda review_id, faculty_id: [
        {"roleName": "fet_lead" if review_id == 7 else "fet_member"},
    ])
    monkeypatch.setattr(review_form_access, "find_assignment_roles", assignments)
    monkeypatch.setattr(review_form_access, "find_ended_assignment_role_names", AsyncMock(return_value=[]))

    assert asyncio.run(guard(None, 7))["actor"]["id"] == 42
    with pytest.raises(HttpError) as exc_info:
        asyncio.run(guard(None, 8))
    assert exc_info.value.status_code == 403
    assert assignments.await_args_list[0].args == (7, 42)
    assert assignments.await_args_list[1].args == (8, 42)


def stub_lead_with_ended_access(monkeypatch, ended_roles):
    monkeypatch.setattr(review_form_access, "require_actor", AsyncMock(return_value={
        "actor": {"id": 42, "roleName": "fet_lead"}, "isAdmin": False,
    }))
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={"reviewType": "tenure"}))
    monkeypatch.setattr(review_form_access, "find_assignment_roles", AsyncMock(return_value=[]))
    monkeypatch.setattr(
        review_form_access, "find_ended_assignment_role_names", AsyncMock(return_value=ended_roles),
    )


def test_a_lead_whose_access_ended_is_told_to_ask_an_admin(monkeypatch):
    stub_lead_with_ended_access(monkeypatch, ["fet_lead"])

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_recommendation_letter_writer(None, 7))

    assert exc_info.value.status_code == 403
    assert "access to this review has ended" in str(exc_info.value)
    assert "Ask an admin to extend it" in str(exc_info.value)


def test_a_member_whose_access_ended_is_not_told_they_can_write_the_letter(monkeypatch):
    stub_lead_with_ended_access(monkeypatch, ["fet_member"])

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_recommendation_letter_writer(None, 7))

    assert str(exc_info.value) == "Only the FET lead can upload this letter"


def test_an_fet_member_whose_access_ended_gets_the_ended_access_message(monkeypatch):
    stub_lead_with_ended_access(monkeypatch, ["fet_member"])

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_fet_assignment(None, 7, "You cannot mark this letter"))

    assert exc_info.value.status_code == 403
    assert "access to this review has ended" in str(exc_info.value)


OBSERVATION = {"review_id": 7, "observer_faculty_id": 42}


def stub_observation_actor(monkeypatch, *, is_admin=False, roles=None, ended_roles=None):
    monkeypatch.setattr(review_form_access, "require_actor", AsyncMock(return_value={
        "actor": {"id": 42, "roleName": "fet_member"}, "isAdmin": is_admin,
    }))
    assignments = AsyncMock(return_value=roles or [])
    ended = AsyncMock(return_value=ended_roles or [])
    monkeypatch.setattr(review_form_access, "find_assignment_roles", assignments)
    monkeypatch.setattr(review_form_access, "find_ended_assignment_role_names", ended)
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "approved",
    }))

    return assignments, ended


def test_an_active_observer_can_edit_their_observation(monkeypatch):
    assignments, ended = stub_observation_actor(monkeypatch, roles=[{"id": 9, "roleName": "fet_member"}])

    result = asyncio.run(review_form_access.require_observation_writer(None, OBSERVATION))

    assert result["actor"]["id"] == 42
    assert result["isAdmin"] is False
    assignments.assert_awaited_once_with(7, 42)
    ended.assert_not_called()


def test_an_observer_whose_access_ended_is_told_to_ask_an_admin(monkeypatch):
    stub_observation_actor(monkeypatch, ended_roles=["fet_member"])

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_observation_writer(None, OBSERVATION))

    assert exc_info.value.status_code == 403
    assert "access to this review has ended" in str(exc_info.value)
    assert "Ask an admin to extend it" in str(exc_info.value)


def test_a_removed_observer_cannot_edit_their_observation(monkeypatch):
    stub_observation_actor(monkeypatch)

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_observation_writer(None, OBSERVATION))

    assert exc_info.value.status_code == 403
    assert str(exc_info.value) == "You cannot edit this observation"


def test_someone_else_cannot_edit_an_observation(monkeypatch):
    assignments, ended = stub_observation_actor(monkeypatch, roles=[{"id": 9, "roleName": "fet_member"}])

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_observation_writer(None, {**OBSERVATION, "observer_faculty_id": 99}))

    assert str(exc_info.value) == "You cannot edit this observation"
    assignments.assert_not_called()
    ended.assert_not_called()


def test_an_admin_can_edit_an_observation_without_an_assignment(monkeypatch):
    assignments, ended = stub_observation_actor(monkeypatch, is_admin=True)

    result = asyncio.run(review_form_access.require_observation_writer(None, {**OBSERVATION, "observer_faculty_id": 99}))

    assert result["isAdmin"] is True
    assignments.assert_not_called()
    ended.assert_not_called()


def stub_open_assignment(monkeypatch, role, aa_status, review_type="tenure"):
    monkeypatch.setattr(review_form_access, "require_actor", AsyncMock(return_value={
        "actor": {"id": 42, "roleName": role}, "isAdmin": False,
    }))
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={
        "reviewType": review_type,
        "aaStatus": aa_status,
    }))
    monkeypatch.setattr(review_form_access, "find_assignment_roles", AsyncMock(return_value=[
        {"id": 9, "roleName": role},
    ]))


@pytest.mark.parametrize("aa_status", ["pending", "returned"])
@pytest.mark.parametrize("role,guard", [
    ("fet_member", review_form_access.require_fet_assignment),
    ("fet_member", review_form_access.require_comprehensive_writer),
    ("fet_lead", review_form_access.require_recommendation_letter_writer),
])
def test_an_open_assignment_cannot_write_before_academic_affairs_approves(monkeypatch, role, guard, aa_status):
    stub_open_assignment(monkeypatch, role, aa_status)

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(guard(None, 7))

    assert exc_info.value.status_code == 403
    assert str(exc_info.value) == "Academic Affairs has not approved this dossier"


def test_an_observer_cannot_edit_before_academic_affairs_approves(monkeypatch):
    stub_observation_actor(monkeypatch, roles=[{"id": 9, "roleName": "fet_member"}])
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "pending",
    }))

    with pytest.raises(HttpError) as exc_info:
        asyncio.run(review_form_access.require_observation_writer(None, OBSERVATION))

    assert str(exc_info.value) == "Academic Affairs has not approved this dossier"


def test_an_annual_review_stays_writable_without_academic_affairs(monkeypatch):
    stub_open_assignment(monkeypatch, "fet_member", None, "annual")

    result = asyncio.run(review_form_access.require_fet_assignment(None, 7))

    assert result["facReviewId"] == 9


def test_an_admin_can_write_the_letter_before_academic_affairs_approves(monkeypatch):
    monkeypatch.setattr(review_form_access, "require_actor", AsyncMock(return_value={
        "actor": {"id": 1, "roleName": "admin"}, "isAdmin": True,
    }))
    monkeypatch.setattr(review_form_access, "require_review", AsyncMock(return_value={
        "reviewType": "tenure",
        "aaStatus": "pending",
    }))
    roles = AsyncMock()
    monkeypatch.setattr(review_form_access, "find_assignment_roles", roles)

    result = asyncio.run(review_form_access.require_recommendation_letter_writer(None, 7))

    assert result["isAdmin"] is True
    roles.assert_not_called()
