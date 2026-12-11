import pytest

from app.errors import HttpError
from app.lib.auth.acting import (
    acting_from_request,
    require_acting_admin,
    require_admin_session,
    role_for_session,
)
from app.request_view import RequestView


def faculty_identity():
    return {
        "facultyId": 12,
        "staffId": None,
        "allowedRoles": ["faculty_member", "department_chair"],
        "faculty": {"id": 12, "firstName": "Ada", "lastName": "Lovelace"},
        "staff": None,
    }


def admin_identity():
    return {
        "facultyId": None,
        "staffId": 4,
        "allowedRoles": ["admin"],
        "faculty": None,
        "staff": {"id": 4, "firstName": "Leo", "lastName": "Griffith", "roleName": "admin"},
    }


def test_query_role_does_not_change_the_hat():
    req = RequestView(
        query={"role": "admin", "roleName": "fet_lead"},
        identity=faculty_identity(),
    )
    acting = acting_from_request(req)

    assert acting["role_name"] == "faculty_member"
    assert acting["is_admin"] is False


def test_session_role_selects_an_allowed_hat():
    identity = faculty_identity()
    identity["activeRole"] = "department_chair"
    req = RequestView(query={"role": "faculty_member"}, identity=identity)
    acting = acting_from_request(req)

    assert acting["role_name"] == "department_chair"
    assert acting["faculty_id"] == 12


def test_removed_session_role_falls_back():
    identity = faculty_identity()
    identity["activeRole"] = "fet_lead"
    acting = acting_from_request(RequestView(identity=identity))

    assert acting["role_name"] == "faculty_member"


def test_non_admin_cannot_act_as_another_person():
    req = RequestView(
        query={"facultyId": "99", "role": "faculty_member"},
        identity=faculty_identity(),
    )
    acting = acting_from_request(req)

    assert acting["faculty_id"] == 12
    assert acting["role_name"] == "faculty_member"


def test_admin_can_masquerade_as_faculty():
    identity = admin_identity()
    identity["activeRole"] = "department_chair"
    identity["activeFacultyId"] = 18
    req = RequestView(
        query={"facultyId": "99", "staffId": "8", "role": "admin"},
        identity=identity,
    )
    acting = acting_from_request(req)

    assert acting["faculty_id"] == 18
    assert acting["staff_id"] is None
    assert acting["role_name"] == "department_chair"
    assert acting["is_admin"] is False


def test_admin_masquerades_as_both_records_of_one_person():
    identity = admin_identity()
    identity["activeRole"] = "atc"
    identity["activeFacultyId"] = 21
    identity["activeStaffId"] = 9
    acting = acting_from_request(RequestView(query={}, identity=identity))

    assert acting["faculty_id"] == 21
    assert acting["staff_id"] == 9
    assert acting["role_name"] == "atc"
    assert acting["is_admin"] is False


def test_masquerade_never_carries_the_admins_own_staff_record():
    identity = admin_identity()
    identity["activeRole"] = "faculty_member"
    identity["activeFacultyId"] = 18
    identity["activeStaffId"] = 4
    acting = acting_from_request(RequestView(query={}, identity=identity))

    assert acting["faculty_id"] == 18
    assert acting["staff_id"] is None


def test_non_admin_ignores_a_different_stored_person():
    identity = faculty_identity()
    identity["activeFacultyId"] = 99
    identity["activeStaffId"] = 4
    acting = acting_from_request(RequestView(query={"facultyId": "99"}, identity=identity))

    assert acting["faculty_id"] == 12
    assert acting["staff_id"] is None


def test_admin_session_is_required_for_admin_lists():
    with pytest.raises(HttpError) as error:
        require_admin_session(RequestView(query={"role": "admin"}))

    assert error.value.status_code == 403
    assert require_admin_session(RequestView(identity=admin_identity()))["staffId"] == 4


def test_admin_pages_work_while_acting_as_admin():
    assert require_acting_admin(RequestView(identity=admin_identity()))["staffId"] == 4


def test_admin_pages_are_off_while_acting_as_faculty():
    identity = admin_identity()
    identity["activeRole"] = "faculty_member"
    identity["activeFacultyId"] = 18
    req = RequestView(identity=identity)

    with pytest.raises(HttpError) as error:
        require_acting_admin(req)

    assert error.value.status_code == 403
    assert require_admin_session(req)["staffId"] == 4


def test_admin_pages_stay_on_in_their_own_other_role():
    identity = admin_identity()
    identity["allowedRoles"] = ["admin", "fet_member"]
    identity["activeRole"] = "fet_member"

    assert require_acting_admin(RequestView(identity=identity))["staffId"] == 4


def test_only_an_allowed_role_can_be_saved():
    with pytest.raises(HttpError) as error:
        role_for_session(faculty_identity(), "admin")

    assert error.value.status_code == 403
    assert role_for_session(faculty_identity(), "department_chair") == "department_chair"


def test_admin_can_save_a_masquerade_role():
    assert role_for_session(admin_identity(), "faculty_member") == "faculty_member"

    with pytest.raises(HttpError) as error:
        role_for_session(admin_identity(), "not_a_role")

    assert error.value.status_code == 400
