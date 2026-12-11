import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.auth import identity as identity_mod
from app.request_view import RequestView


def identity_config(monkeypatch):
    monkeypatch.setattr(
        identity_mod,
        "load_oidc_config",
        lambda: {"issuer": "https://idp.example.edu", "audience": "app", "email_claim": "email"},
    )


def test_faculty_account_gets_office_and_fet_roles(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(
        identity_mod,
        "find_faculty_by_email",
        AsyncMock(return_value={"id": 12, "firstName": "Ada", "lastName": "Lovelace", "department": "Math"}),
    )
    monkeypatch.setattr(identity_mod, "find_staff_by_email", AsyncMock(return_value=None))
    monkeypatch.setattr(
        identity_mod,
        "find_faculty_office_roles",
        AsyncMock(return_value=["department_chair"]),
    )
    monkeypatch.setattr(
        identity_mod,
        "find_faculty_assignment_roles",
        AsyncMock(return_value=["fet_lead"]),
    )

    person = asyncio.run(identity_mod.identity_from_claims({"email": "ada@college.edu"}))

    assert person["facultyId"] == 12
    assert person["staffId"] is None
    assert person["allowedRoles"] == ["faculty_member", "department_chair", "fet_lead"]
    assert person["landingPath"].startswith("/facultylandingpage")


def test_staff_account_uses_staff_role(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=None))
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={
            "id": 4, "firstName": "Leo", "lastName": "Griffith", "roleName": "admin", "roleNames": ["admin"],
        }),
    )

    person = asyncio.run(identity_mod.identity_from_claims({"email": "leo@college.edu"}))

    assert person["staffId"] == 4
    assert person["allowedRoles"] == ["admin"]
    assert person["landingPath"] == "/home"


def test_unknown_email_is_not_provisioned(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=None))
    monkeypatch.setattr(identity_mod, "find_staff_by_email", AsyncMock(return_value=None))

    with pytest.raises(HttpError) as error:
        asyncio.run(identity_mod.identity_from_claims({"email": "nobody@college.edu"}))

    assert error.value.status_code == 403


def test_missing_email_claim_is_not_provisioned(monkeypatch):
    identity_config(monkeypatch)

    with pytest.raises(HttpError) as error:
        asyncio.run(identity_mod.identity_from_claims({"sub": "abc"}))

    assert error.value.status_code == 403


def test_request_view_can_carry_identity():
    req = RequestView(identity={"facultyId": 9, "allowedRoles": ["faculty_member"]})

    assert req.identity is not None
    assert req.identity["facultyId"] == 9


def test_staff_account_gets_every_current_staff_role(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=None))
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={"id": 4, "firstName": "Ann", "lastName": "Lee", "roleNames": ["admin", "provost"]}),
    )

    person = asyncio.run(identity_mod.identity_from_claims({"email": "ann@college.edu"}))

    assert person["allowedRoles"] == ["admin", "provost"]


def test_staff_with_every_role_revoked_is_told_they_have_no_access(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=None))
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={"id": 4, "firstName": "Ann", "lastName": "Lee", "roleNames": []}),
    )

    with pytest.raises(HttpError) as error:
        asyncio.run(identity_mod.identity_from_claims({"email": "ann@college.edu"}))

    assert error.value.status_code == 403
    assert str(error.value) == identity_mod.NO_ROLES_MESSAGE


def test_faculty_with_revoked_admin_signs_in_as_faculty_only(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(
        identity_mod,
        "find_faculty_by_email",
        AsyncMock(return_value={"id": 12, "firstName": "Ada", "lastName": "Lovelace"}),
    )
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={"id": 4, "firstName": "Ada", "lastName": "Lovelace", "roleNames": []}),
    )
    monkeypatch.setattr(identity_mod, "find_faculty_office_roles", AsyncMock(return_value=[]))
    monkeypatch.setattr(identity_mod, "find_faculty_assignment_roles", AsyncMock(return_value=[]))

    person = asyncio.run(identity_mod.identity_from_claims({"email": "ada@college.edu"}))

    assert person["allowedRoles"] == ["faculty_member"]
    assert person["staffId"] is None


def test_president_with_a_faculty_record_is_not_faculty(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(
        identity_mod,
        "find_faculty_by_email",
        AsyncMock(return_value={"id": 30, "firstName": "Gail", "lastName": "Moss", "department": "History"}),
    )
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={
            "id": 8, "firstName": "Gail", "lastName": "Moss", "roleName": "president", "roleNames": ["president"],
        }),
    )
    office_roles = AsyncMock(return_value=["department_chair"])
    monkeypatch.setattr(identity_mod, "find_faculty_office_roles", office_roles)
    monkeypatch.setattr(identity_mod, "find_faculty_assignment_roles", AsyncMock(return_value=["fet_lead"]))

    person = asyncio.run(identity_mod.identity_from_claims({"email": "gail@college.edu"}))

    assert person["facultyId"] is None
    assert person["staffId"] == 8
    assert person["allowedRoles"] == ["president"]
    office_roles.assert_not_called()


DEPARTED_FACULTY = {"id": 12, "firstName": "Ada", "lastName": "Lovelace", "leftOn": "2026-12-01"}


def test_faculty_who_left_cannot_log_in(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=DEPARTED_FACULTY))
    monkeypatch.setattr(identity_mod, "find_staff_by_email", AsyncMock(return_value=None))

    with pytest.raises(HttpError) as error:
        asyncio.run(identity_mod.identity_from_claims({"email": "ada@college.edu"}))

    assert error.value.status_code == 403
    assert str(error.value) == identity_mod.LEFT_MESSAGE


def test_faculty_who_left_keeps_only_their_staff_access(monkeypatch):
    identity_config(monkeypatch)
    monkeypatch.setattr(identity_mod, "find_faculty_by_email", AsyncMock(return_value=DEPARTED_FACULTY))
    monkeypatch.setattr(
        identity_mod,
        "find_staff_by_email",
        AsyncMock(return_value={
            "id": 4, "firstName": "Ada", "lastName": "Lovelace", "roleName": "provost", "roleNames": ["provost"],
        }),
    )

    person = asyncio.run(identity_mod.identity_from_claims({"email": "ada@college.edu"}))

    assert person["facultyId"] is None
    assert person["allowedRoles"] == ["provost"]
