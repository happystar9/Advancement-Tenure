from app.lib.auth.office_scope import (
    OFFICE_ROLES,
    is_acting_in_office,
    is_office_role,
    office_covers_owner,
    office_scope_field,
)


CHAIR = {"department": "Biology", "division": "Science", "officeName": "department_chair"}
DEAN = {"department": "Chemistry", "division": "Science", "officeName": "division_dean"}


def test_only_chairs_and_deans_are_office_roles():
    assert OFFICE_ROLES == ("department_chair", "division_dean")
    assert is_office_role("department_chair")
    assert is_office_role("division_dean")
    assert not is_office_role("faculty_member")
    assert not is_office_role("fet_member")
    assert not is_office_role(None)


def test_chair_scope_is_department_and_dean_scope_is_division():
    assert office_scope_field("department_chair") == "department"
    assert office_scope_field("division_dean") == "division"
    assert office_scope_field("admin") is None


def test_acting_in_office_needs_the_office_held():
    assert is_acting_in_office(CHAIR, "department_chair")
    assert not is_acting_in_office(CHAIR, "division_dean")
    assert not is_acting_in_office({"officeName": "admin"}, "admin")


def test_chair_covers_their_department_only():
    assert office_covers_owner(CHAIR, {"department": "Biology"}, "department_chair")
    assert not office_covers_owner(CHAIR, {"department": "History", "division": "Science"}, "department_chair")


def test_dean_covers_their_division_only():
    assert office_covers_owner(DEAN, {"division": "Science"}, "division_dean")
    assert not office_covers_owner(DEAN, {"division": "Humanities"}, "division_dean")


def test_role_must_match_the_office_held():
    assert not office_covers_owner(CHAIR, {"division": "Science"}, "division_dean")
    assert not office_covers_owner({**CHAIR, "officeName": None}, {"department": "Biology"}, "department_chair")


def test_missing_scope_or_people_cover_nothing():
    assert not office_covers_owner({**CHAIR, "department": None}, {"department": None}, "department_chair")
    assert not office_covers_owner(None, {"department": "Biology"}, "department_chair")
    assert not office_covers_owner(CHAIR, None, "department_chair")
