import asyncio

from app.lib.audit import request_actor as masquerade_target
from app.lib.audit.request_actor import find_masquerade_target, is_masquerading

ADMIN = {"facultyId": None, "staffId": 4, "allowedRoles": ["admin"]}
FACULTY = {"facultyId": 3, "staffId": None, "allowedRoles": ["faculty_member"]}


def test_is_masquerading_needs_an_admin_acting_as_someone_else():
    assert is_masquerading(ADMIN, {"is_admin": False}) is True
    assert is_masquerading(ADMIN, {"is_admin": True}) is False
    assert is_masquerading(FACULTY, {"is_admin": False}) is False


def test_find_masquerade_target_names_the_person_being_acted_as(monkeypatch):
    async def fake_find_faculty(faculty_id):
        return {"id": faculty_id, "firstName": "Laura", "lastName": "Parker"}

    monkeypatch.setattr(masquerade_target, "find_faculty_by_id", fake_find_faculty)
    acting = {"faculty_id": 3, "staff_id": None, "role_name": "faculty_member", "is_admin": False}

    assert asyncio.run(find_masquerade_target(ADMIN, acting)) == {
        "facultyId": 3,
        "staffId": None,
        "roleName": "faculty_member",
        "personName": "Laura Parker",
    }


def test_find_masquerade_target_is_none_when_the_admin_acts_as_themselves():
    acting = {"faculty_id": None, "staff_id": 4, "role_name": "admin", "is_admin": True}

    assert asyncio.run(find_masquerade_target(ADMIN, acting)) is None
