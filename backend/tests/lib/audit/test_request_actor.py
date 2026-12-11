from app.lib.audit.request_actor import (
    actor_from_people,
    to_person_name,
)


def test_to_person_name_joins_first_and_last_name():
    assert to_person_name({"firstName": "Laura", "lastName": "Parker"}) == "Laura Parker"


def test_to_person_name_falls_back_to_unknown_when_the_person_is_missing():
    assert to_person_name(None) == "Unknown"


def test_actor_from_people_uses_faculty_identity_and_the_acting_role():
    faculty = {"id": 3, "firstName": "Laura", "lastName": "Parker", "roleName": "faculty_member"}
    actor = actor_from_people(
        faculty_id=3,
        staff_id=None,
        role_name="fet_member",
        faculty=faculty,
        staff=None,
    )

    assert actor["facultyId"] == 3
    assert actor["staffId"] is None
    assert actor["personName"] == "Laura Parker"
    assert actor["roleName"] == "fet_member"
    assert actor["isUnusual"] is False


def test_actor_from_people_uses_staff_identity():
    staff = {"id": 4, "firstName": "Leo", "lastName": "Griffith", "roleName": "admin"}
    actor = actor_from_people(
        faculty_id=None,
        staff_id=4,
        role_name="admin",
        faculty=None,
        staff=staff,
    )

    assert actor["staffId"] == 4
    assert actor["facultyId"] is None
    assert actor["personName"] == "Leo Griffith"
    assert actor["roleName"] == "admin"
