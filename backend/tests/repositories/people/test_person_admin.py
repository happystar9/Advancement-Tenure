from app.repositories.people.person_admin import merge_admin_people


def faculty_row(**overrides):
    return {
        "id": 21,
        "first_name": "Danielle",
        "last_name": "Larsen",
        "email": "danielle.larsen@college.edu",
        "department": "Education and Family Studies",
        "division": "Social and Behavioral Sciences",
        "rank": "Associate Professor",
        "tenure_status": "Tenured",
        "role_name": "faculty_member",
        "role_names": ["faculty_member"],
        **overrides,
    }


def staff_row(**overrides):
    return {
        "id": 9,
        "first_name": "Danielle",
        "last_name": "Larsen",
        "email": "Danielle.Larsen@college.edu",
        "role_name": "atc",
        "role_names": ["atc"],
        **overrides,
    }


def test_faculty_and_staff_with_the_same_email_are_one_person():
    people = merge_admin_people([faculty_row()], [staff_row()])

    assert len(people) == 1
    assert people[0]["kind"] == "faculty"
    assert people[0]["facultyId"] == 21
    assert people[0]["staffId"] == 9
    assert people[0]["roleName"] == "faculty_member"
    assert people[0]["roleNames"] == ["faculty_member", "atc"]


def test_different_emails_stay_separate_people():
    people = merge_admin_people([faculty_row()], [staff_row(email="d.larsen@college.edu")])

    assert [person["kind"] for person in people] == ["faculty", "staff"]
    assert people[0]["staffId"] is None
    assert people[1]["facultyId"] is None
    assert people[1]["roleNames"] == ["atc"]


def test_every_role_is_kept_in_role_order():
    faculty = faculty_row(
        role_name="department_chair",
        role_names=["faculty_member", "department_chair", "fet_lead"],
    )
    staff = staff_row(role_names=["atc", "admin"])
    people = merge_admin_people([faculty], [staff])

    assert people[0]["roleNames"] == [
        "faculty_member",
        "department_chair",
        "fet_lead",
        "admin",
        "atc",
    ]


def test_a_missing_email_never_merges():
    people = merge_admin_people([faculty_row(email="")], [staff_row(email="")])

    assert len(people) == 2


def test_a_provost_with_a_faculty_record_is_administration_only():
    staff = staff_row(role_name="provost", role_names=["provost"])
    people = merge_admin_people([faculty_row()], [staff])

    assert len(people) == 1
    assert people[0]["kind"] == "staff"
    assert people[0]["facultyId"] is None
    assert people[0]["roleNames"] == ["provost"]
