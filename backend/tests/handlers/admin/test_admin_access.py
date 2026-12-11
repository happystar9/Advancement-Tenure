import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from app.errors import HttpError
from app.handlers.admin import access_handlers as handler
from app.handlers.admin import access_handlers as list_handler
from app.request_view import RequestView

ADMIN = {"staffId": 2, "allowedRoles": ["admin"]}


@pytest.fixture
def fakes(monkeypatch):
    fakes = {
        "audit": AsyncMock(),
        "grant": AsyncMock(return_value=8),
        "revoke": AsyncMock(),
        "grant_office": AsyncMock(return_value=[12, 30]),
        "end_office": AsyncMock(return_value=12),
        "match": AsyncMock(return_value="Biology"),
        "sync": Mock(),
    }
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: ADMIN)
    monkeypatch.setattr(handler, "grant_staff_role", fakes["grant"])
    monkeypatch.setattr(handler, "revoke_staff_role", fakes["revoke"])
    monkeypatch.setattr(handler, "grant_office", fakes["grant_office"])
    monkeypatch.setattr(handler, "end_office", fakes["end_office"])
    monkeypatch.setattr(handler, "match_office_to_banner", fakes["match"])
    monkeypatch.setattr(handler, "find_staff_name", AsyncMock(return_value="Ada Lovelace"))
    monkeypatch.setattr(handler, "find_faculty_name", AsyncMock(return_value="Ada Lovelace"))
    monkeypatch.setattr(handler, "record_audit", fakes["audit"])
    monkeypatch.setattr(handler, "queue_admin_sharepoint_sync", fakes["sync"])

    return fakes


def grant(body):
    return asyncio.run(handler.handle_post_access_grant(RequestView(body=body)))


def revoke(body):
    return asyncio.run(handler.handle_post_access_revoke(RequestView(body=body)))


def test_admin_grant_records_who_granted_it_audits_and_syncs_sharepoint(fakes):
    result = grant({"role": "admin", "kind": "faculty", "id": 12})

    assert result["json"] == {"staffId": 8}
    fakes["grant"].assert_awaited_once_with("faculty", 12, "admin", 2, None)
    entry = fakes["audit"].await_args.args[1]
    assert entry["action"] == "add"
    assert entry["summary"] == "Granted Admin access to Ada Lovelace"
    fakes["sync"].assert_called_once_with()


def test_other_staff_role_grants_do_not_touch_admin_sharepoint_access(fakes):
    grant({"role": "atc", "kind": "staff", "id": 4})

    fakes["grant"].assert_awaited_once_with("staff", 4, "atc", 2, None)
    assert fakes["audit"].await_args.args[1]["summary"] == "Granted A&T Committee access to Ada Lovelace"
    fakes["sync"].assert_not_called()


def test_new_staff_grant_creates_the_person_with_the_role(fakes):
    result = grant({"role": "admin", "kind": "new", "firstName": " Amy ", "lastName": "Smith",
                    "email": "amy.smith@snow.edu"})

    person = {"firstName": "Amy", "lastName": "Smith", "email": "amy.smith@snow.edu"}
    assert result["json"] == {"staffId": 8}
    fakes["grant"].assert_awaited_once_with("new", None, "admin", 2, person)
    assert fakes["audit"].await_args.args[1]["details"]["newStaff"] == person
    fakes["sync"].assert_called_once_with()


def test_chair_grant_starts_an_office_and_audits_the_place(fakes):
    result = grant({"role": "department_chair", "kind": "faculty", "id": 12, "place": "Biology"})

    assert result["json"] == {"facultyId": 12}
    fakes["grant_office"].assert_awaited_once_with(12, "department_chair", "Biology", 2)
    fakes["grant"].assert_not_awaited()
    entry = fakes["audit"].await_args.args[1]
    assert entry["tableName"] == "faculty_office"
    assert entry["summary"] == "Made Ada Lovelace Department Chair of Biology"


def test_grant_rejects_a_bad_body_without_writing(fakes):
    with pytest.raises(HttpError) as error:
        grant({"role": "admin", "kind": "nobody", "id": 12})

    assert error.value.status_code == 400
    fakes["grant"].assert_not_awaited()
    fakes["audit"].assert_not_awaited()


def test_admin_revoke_records_who_revoked_it_and_syncs_sharepoint(fakes):
    revoke({"role": "admin", "id": "5"})

    fakes["revoke"].assert_awaited_once_with(5, "admin", 2)
    entry = fakes["audit"].await_args.args[1]
    assert entry["action"] == "remove"
    assert entry["summary"] == "Revoked Admin access from Ada Lovelace"
    fakes["sync"].assert_called_once_with()


def test_dean_revoke_ends_the_office(fakes):
    revoke({"role": "division_dean", "id": 40})

    fakes["end_office"].assert_awaited_once_with(40, "division_dean", 2)
    fakes["revoke"].assert_not_awaited()
    assert fakes["audit"].await_args.args[1]["summary"] == "Ended Ada Lovelace's Division Dean office"


def test_a_refused_revoke_is_not_audited(fakes):
    fakes["revoke"].side_effect = HttpError(409, "The last admin cannot be revoked")

    with pytest.raises(HttpError) as error:
        revoke({"role": "admin", "id": 5})

    assert error.value.status_code == 409
    fakes["audit"].assert_not_awaited()
    fakes["sync"].assert_not_called()


def test_match_banner_applies_banner_and_audits(fakes):
    result = asyncio.run(handler.handle_post_access_match_banner(
        RequestView(body={"role": "department_chair", "facultyId": 12}),
    ))

    assert result["json"] == {"facultyId": 12, "bannerValue": "Biology"}
    fakes["match"].assert_awaited_once_with(12, "department_chair", 2)
    assert fakes["audit"].await_args.args[1]["summary"] == "Matched Ada Lovelace's Department Chair office to Banner"


def access_row(**overrides):
    return {
        "source": "staff", "grant_id": 1, "role_name": "admin", "place": None,
        "staff_id": 5, "first_name": "Ada", "last_name": "Lovelace", "email": "ada@college.edu",
        "department": "Math", "granted_at": None, "granted_by": "", "revoked_at": None, "revoked_by": "",
        "faculty_id": 12, "staff_role_names": ["admin", "atc"], **overrides,
    }


def test_list_shows_the_roles_a_person_keeps_after_a_revoke(monkeypatch):
    monkeypatch.setattr(list_handler, "require_acting_admin", lambda _req: ADMIN)
    monkeypatch.setattr(list_handler, "find_access_rows", AsyncMock(return_value=[
        access_row(),
        access_row(grant_id=2, staff_id=6, faculty_id=None, staff_role_names=["admin"]),
        access_row(grant_id=3, staff_id=7, revoked_at="2026-11-01T00:00:00Z", staff_role_names=[]),
        access_row(source="office", grant_id=4, role_name="department_chair", place="Math",
                   staff_role_names=["admin", "atc"]),
    ]))
    office_roles = AsyncMock(return_value=["department_chair"])
    monkeypatch.setattr("app.lib.auth.identity.find_faculty_office_roles", office_roles)
    monkeypatch.setattr(list_handler, "find_faculty_office_roles", office_roles)
    monkeypatch.setattr("app.lib.auth.identity.find_faculty_assignment_roles", AsyncMock(return_value=[]))

    result = asyncio.run(list_handler.handle_get_access(RequestView(query={"scope": "all"})))
    kept = [row["keptRoles"] for row in result["json"]["access"]]

    assert kept == [
        ["faculty_member", "department_chair", "atc"],
        [],
        [],
        ["faculty_member", "admin", "atc"],
    ]


def test_a_co_chair_keeps_the_chair_role_when_one_department_ends(monkeypatch):
    monkeypatch.setattr(list_handler, "require_acting_admin", lambda _req: ADMIN)
    monkeypatch.setattr(list_handler, "find_access_rows", AsyncMock(return_value=[
        access_row(source="office", role_name="department_chair", place="Math", staff_role_names=[]),
    ]))
    office_roles = AsyncMock(return_value=["department_chair", "department_chair"])
    monkeypatch.setattr("app.lib.auth.identity.find_faculty_office_roles", office_roles)
    monkeypatch.setattr(list_handler, "find_faculty_office_roles", office_roles)
    monkeypatch.setattr("app.lib.auth.identity.find_faculty_assignment_roles", AsyncMock(return_value=[]))

    result = asyncio.run(list_handler.handle_get_access(RequestView(query={})))

    assert result["json"]["access"][0]["keptRoles"] == ["faculty_member", "department_chair"]
