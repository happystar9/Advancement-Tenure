import pytest

from app.lib.people.tenure_status import is_reviewed_faculty, is_tenure_line


@pytest.mark.parametrize(
    ("status", "expected"),
    [("Tenured", True), ("On Track", True), ("Ineligible", False), (None, False)],
)
def test_only_tenured_and_tenure_track_are_tenure_line(status, expected):
    assert is_tenure_line(status) is expected


def test_adjuncts_and_staff_are_not_reviewed_faculty():
    assert is_reviewed_faculty({"tenureStatus": "Ineligible"}) is False
    assert is_reviewed_faculty({"tenureStatus": None}) is False
    assert is_reviewed_faculty({"tenureStatus": "On Track"}) is True


def test_chairs_and_deans_are_reviewed_faculty_whatever_their_status():
    assert is_reviewed_faculty({"tenureStatus": None, "officeName": "department_chair"}) is True
    assert is_reviewed_faculty({"tenureStatus": "Ineligible", "officeName": "division_dean"}) is True
