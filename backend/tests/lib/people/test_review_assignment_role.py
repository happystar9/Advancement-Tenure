from app.lib.auth.roles import uses_review_assignment_role


def test_fet_lead_and_member_come_from_the_review_assignment():
    assert uses_review_assignment_role("fet_lead") is True
    assert uses_review_assignment_role("fet_member") is True


def test_person_roles_stay_on_the_person():
    assert uses_review_assignment_role("faculty_member") is False
    assert uses_review_assignment_role("department_chair") is False
    assert uses_review_assignment_role("division_dean") is False
