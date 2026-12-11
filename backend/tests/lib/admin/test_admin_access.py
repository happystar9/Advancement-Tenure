from app.lib.admin.admin_access import (
    admin_email_error,
    office_banner_status,
    parse_grant_body,
    parse_match_banner_body,
    parse_revoke_body,
    parse_scope,
    revoke_error,
    to_access_row,
    to_candidate,
)
from app.repositories.people.staff_repository import to_staff


def test_another_admin_can_be_revoked_while_one_remains():
    assert revoke_error("admin", 5, 2, [2, 5]) is None


def test_an_admin_cannot_revoke_themselves():
    assert revoke_error("admin", 2, 2, [2, 5]) == (409, "You cannot revoke your own admin access")


def test_the_last_admin_cannot_be_revoked():
    assert revoke_error("admin", 5, 2, [5]) == (409, "The last admin cannot be revoked")


def test_someone_without_the_role_cannot_have_it_revoked():
    assert revoke_error("admin", 9, 2, [2, 5]) == (404, "That person does not have Admin access")
    assert revoke_error("provost", 9, 2, [5]) == (404, "That person does not have Provost access")


def test_the_last_holder_of_other_roles_can_be_revoked_including_yourself():
    assert revoke_error("provost", 5, 2, [5]) is None
    assert revoke_error("atc", 2, 2, [2]) is None


def test_scope_defaults_to_current():
    assert parse_scope("revoked") == "revoked"
    assert parse_scope("all") == "all"
    assert parse_scope("everyone") == "current"
    assert parse_scope(None) == "current"


def test_grant_body_needs_a_known_role_kind_and_positive_id():
    assert parse_grant_body({"role": "provost", "kind": "faculty", "id": "12"}) == (
        {"role": "provost", "kind": "faculty", "personId": 12, "place": "", "newStaff": None}, None,
    )
    assert parse_grant_body({"role": "admin", "kind": "staff", "id": 3})[1] is None
    assert parse_grant_body({"role": "fet_member", "kind": "staff", "id": 3})[1]
    assert parse_grant_body({"role": "admin", "kind": "student", "id": 3})[1]
    assert parse_grant_body({"role": "admin", "kind": "staff", "id": 0})[1]
    assert parse_grant_body(None)[1]


def test_chair_and_dean_grants_need_faculty_and_a_place():
    chair = {"role": "department_chair", "kind": "faculty", "id": 4, "place": " Biology "}

    assert parse_grant_body(chair) == (
        {"role": "department_chair", "kind": "faculty", "personId": 4, "place": "Biology", "newStaff": None}, None,
    )
    assert parse_grant_body({**chair, "place": "  "})[1] == "Pick a department or division"
    assert parse_grant_body({**chair, "kind": "staff"})[1] == "Only faculty can be a chair or a dean"
    assert parse_grant_body({**chair, "place": "x" * 149})[1]


def new_staff(**overrides):
    return {"role": "admin", "kind": "new", "firstName": "Amy", "lastName": "Smith",
            "email": "amy.smith@snow.edu", **overrides}


def test_a_new_staff_member_needs_no_id_but_needs_a_name_and_email():
    grant, error = parse_grant_body(new_staff(email=" amy.smith@snow.edu "))

    assert error is None
    assert grant is not None
    assert grant["personId"] is None
    assert grant["newStaff"] == {"firstName": "Amy", "lastName": "Smith", "email": "amy.smith@snow.edu"}


def test_a_new_staff_email_is_stored_lowercase():
    grant = parse_grant_body(new_staff(email="Amy.Smith@Snow.EDU"))[0]

    assert grant is not None
    assert grant["newStaff"]["email"] == "amy.smith@snow.edu"


def test_a_new_staff_member_with_bad_details_is_refused():
    assert parse_grant_body(new_staff(firstName=" "))[1] == "Enter a first and last name"
    assert parse_grant_body(new_staff(lastName="x" * 65))[1] == "Names can be at most 64 characters"
    assert parse_grant_body(new_staff(email="amy"))[1] == "Enter a valid email address"
    assert parse_grant_body(new_staff(email="a b@snow.edu"))[1] == "Enter a valid email address"
    assert parse_grant_body(new_staff(email="a" * 120 + "@snow.edu"))[1] == "Email can be at most 128 characters"


def test_admin_access_needs_a_snow_edu_email():
    assert admin_email_error("admin", "Amy.Smith@Snow.edu") is None
    assert admin_email_error("admin", "amy@gmail.com") == "Admin access can only go to a @snow.edu email"
    assert admin_email_error("admin", "amy@students.snow.edu") is not None
    assert admin_email_error("admin", "amy@snow.edu.evil.com") is not None
    assert admin_email_error("admin", None) is not None


def test_other_roles_can_go_to_any_email():
    assert admin_email_error("board_of_trustees", "amy@gmail.com") is None
    assert admin_email_error("atc", "amy@gmail.com") is None


def test_board_of_trustees_access_can_be_granted_to_anyone():
    assert parse_grant_body({"role": "board_of_trustees", "kind": "faculty", "id": 4})[1] is None
    assert parse_grant_body({"role": "board_of_trustees", "kind": "staff", "id": 4})[1] is None
    assert parse_grant_body(new_staff(role="board_of_trustees"))[1] is None


def test_the_last_board_member_can_be_revoked():
    assert revoke_error("board_of_trustees", 5, 2, [5]) is None
    assert revoke_error("board_of_trustees", 9, 2, [5]) == (404, "That person does not have Board of Trustees access")


def test_a_new_staff_member_cannot_be_made_a_chair_or_dean():
    error = parse_grant_body(new_staff(role="division_dean", place="Fine Arts"))[1]

    assert error == "Only faculty can be a chair or a dean"


def test_revoke_and_match_bodies():
    assert parse_revoke_body({"role": "division_dean", "id": "7"}) == ({"role": "division_dean", "id": 7}, None)
    assert parse_revoke_body({"role": "board_of_trustees", "id": 7}) == ({"role": "board_of_trustees", "id": 7}, None)
    assert parse_revoke_body({"role": "fet_lead", "id": 7})[1]
    assert parse_match_banner_body({"role": "department_chair", "facultyId": 3}) == (
        {"role": "department_chair", "facultyId": 3}, None,
    )
    assert parse_match_banner_body({"role": "admin", "facultyId": 3})[1]


def test_office_banner_status_compares_against_every_place_banner_sent():
    assert office_banner_status(None, "Biology", True) == "not_pulled"
    assert office_banner_status("Biology", "Biology", True) == "matches"
    assert office_banner_status("Art; Biology", "Biology", True) == "matches"
    assert office_banner_status("", "Biology", True) == "differs"
    assert office_banner_status("Art", "Biology", True) == "differs"


def test_an_ended_office_differs_when_banner_still_lists_it():
    assert office_banner_status("Biology", "Biology", False) == "differs"
    assert office_banner_status("", "Biology", False) == "matches"


def test_candidates_get_a_key_unique_across_faculty_and_staff():
    faculty = to_candidate({"kind": "faculty", "id": 4, "first_name": "Ada", "last_name": "Lovelace",
                            "email": "ada@college.edu", "detail": "Math", "division": "Science",
                            "banner_chair": "Math"})
    staff = to_candidate({"kind": "staff", "id": 4, "first_name": "Leo", "last_name": "Griffith",
                          "email": "leo@college.edu", "detail": None})

    assert faculty["id"] != staff["id"]
    assert faculty["department"] == "Math"
    assert faculty["division"] == "Science"
    assert staff["division"] == ""
    assert faculty["bannerChair"] == "Math"
    assert staff["department"] == "Staff"
    assert staff["bannerDean"] is None


def staff_row(**overrides):
    return {
        "source": "staff", "grant_id": 11, "role_name": "admin", "place": None,
        "staff_id": 2, "faculty_id": None, "first_name": "Stu", "last_name": "IT2", "email": "stu@snow.edu",
        "department": None, "granted_at": None, "granted_by": "", "revoked_at": None, "revoked_by": "",
        **overrides,
    }


def test_access_row_marks_status_self_and_role():
    row = to_access_row(staff_row(), 2, ["provost"])

    assert row["id"] == "staff-11"
    assert row["status"] == "Active"
    assert row["isSelf"] is True
    assert row["roleLabel"] == "Admin"
    assert row["keptRoles"] == ["provost"]
    assert row["banner"] is None
    assert to_access_row(staff_row(revoked_at="2026-11-03"), 7, [])["status"] == "Revoked"


def test_office_rows_without_a_staff_account_are_never_self():
    row = to_access_row(staff_row(source="office", staff_id=None, role_name="department_chair",
                                  place="Biology", banner_value="Biology", our_value="Art; Biology"), None, [])

    assert row["isSelf"] is False
    assert row["banner"] == {
        "status": "matches", "value": "Biology", "ourValue": "Art; Biology", "hasOpenConflict": False,
    }


def test_access_row_has_photo_only_when_person_is_faculty_with_badger_id():
    assert to_access_row(staff_row(badger_id="D00123"), 7, [])["photoUrl"] == "/api/people/photos/D00123"
    assert to_access_row(staff_row(), 7, [])["photoUrl"] is None


def test_staff_role_names_put_admin_ahead_of_other_staff_roles():
    staff = to_staff({"id": 1, "first_name": "Ann", "last_name": "Lee", "email": "ann@college.edu",
                      "role_names": ["provost", "admin"]})

    assert staff["roleNames"] == ["admin", "provost"]
    assert staff["roleName"] == "admin"


def test_staff_with_no_current_roles_has_no_role_name():
    staff = to_staff({"id": 1, "first_name": "Ann", "last_name": "Lee", "email": "ann@college.edu",
                      "role_names": []})

    assert staff["roleNames"] == []
    assert staff["roleName"] is None
