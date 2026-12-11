from datetime import date, datetime

import pytest

from app.lib.banner.banner_person import (
    banner_offices,
    banner_person,
    people_to_sync,
    skip_reason,
    tenure_status_from_banner,
)

DIVISIONS = {"MATH": "School of Natural Sciences and Mathematics"}


def person_from(row):
    return banner_person(row, DIVISIONS)


def banner_row(**overrides):
    row = {
        "BANNER_ID": "1234567890",
        "FIRST_NAME": " Ada ",
        "LAST_NAME": "Lovelace",
        "COLLEGE_EMAIL": "Ada.Lovelace@Example.edu",
        "FIRST_HIRE_DATE": datetime(2019, 8, 19),
        "RANK": "Assistant Professor",
        "RANK_START_DATE": datetime(2021, 8, 18),
        "TENURE_STATUS": "On Track",
        "TENURE_DATE": datetime(2019, 8, 19),
        "DEPARTMENT_CODE": "MATH",
        "DEPARTMENT": "Mathematics",
        "IS_CHAIR": "N",
        "IS_DEAN": "N",
        "EMPLOYEE_CLASS": "Full-time Faculty",
        "HAS_TAUGHT_RECENTLY": "N",
    }
    row.update(overrides)

    return row


def test_banner_row_maps_to_faculty_columns():
    person = person_from(banner_row())

    assert person["banner_id"] == "1234567890"
    assert person["badger_id"] == "1234567890"
    assert person["first_name"] == "Ada"
    assert person["email"] == "ada.lovelace@example.edu"
    assert person["rank"] == "Assistant Professor"
    assert person["tenure_status"] == "On Track"
    assert person["first_hire_date"] == date(2019, 8, 19)
    assert person["rank_started_on"] == date(2021, 8, 18)
    assert person["employee_class"] == "Full-time Faculty"
    assert person["offices"] == set()
    assert person["job_title"] is None


def test_primary_job_title_is_kept_as_a_hint():
    person = person_from(banner_row(PRIMARY_JOB_TITLE=" Associate Professor, Dean "))

    assert person["job_title"] == "Associate Professor, Dean"


def test_tenure_date_is_kept_only_for_tenured_faculty():
    on_track = person_from(banner_row())
    tenured = person_from(banner_row(TENURE_STATUS="Tenured", TENURE_DATE=datetime(2020, 5, 1)))

    assert on_track["tenure_awarded_on"] is None
    assert tenured["tenure_awarded_on"] == date(2020, 5, 1)


def test_division_comes_from_the_department_code():
    person = person_from(banner_row(DEPARTMENT="Math (renamed)"))

    assert person["department"] == "Math (renamed)"
    assert person["division"] == "School of Natural Sciences and Mathematics"


def test_department_without_a_school_has_no_division():
    person = person_from(banner_row(DEPARTMENT_CODE="NR", DEPARTMENT="Natural Resources"))

    assert person["division"] is None
    assert skip_reason(person) is None


def test_blank_department_still_syncs():
    person = person_from(banner_row(DEPARTMENT_CODE=None, DEPARTMENT=None))

    assert person["department"] is None
    assert person["division"] is None
    assert skip_reason(person) is None


def test_numeric_banner_id_and_blank_rank_are_cleaned():
    person = person_from(banner_row(BANNER_ID=987654321012, RANK=None))

    assert person["banner_id"] == "987654321012"
    assert person["rank"] is None


@pytest.mark.parametrize(
    ("value", "expected"),
    [("Tenured", "Tenured"), ("on track", "On Track"), ("INELIGIBLE", "Ineligible"), (None, None), ("Other", None)],
)
def test_tenure_status_matches_banner_values_without_case(value, expected):
    assert tenure_status_from_banner(value) == expected


@pytest.mark.parametrize(
    ("is_chair", "is_dean", "expected"),
    [
        ("Y", "N", {"department_chair"}),
        ("N", "Y", {"division_dean"}),
        ("Y", "Y", {"department_chair", "division_dean"}),
        ("N", "N", set()),
        (None, None, set()),
    ],
)
def test_offices_come_from_the_chair_and_dean_flags(is_chair, is_dean, expected):
    assert banner_offices(banner_row(IS_CHAIR=is_chair, IS_DEAN=is_dean)) == expected


def test_tenure_track_and_tenured_people_are_synced():
    assert skip_reason(person_from(banner_row())) is None
    assert skip_reason(person_from(banner_row(TENURE_STATUS="Tenured"))) is None


@pytest.mark.parametrize("status", ["Ineligible", None])
def test_adjuncts_who_taught_in_the_last_year_are_synced(status):
    person = person_from(banner_row(TENURE_STATUS=status, RANK=None, HAS_TAUGHT_RECENTLY="Y"))

    assert skip_reason(person) is None
    assert person["tenure_status"] == status


@pytest.mark.parametrize("status", ["Ineligible", None])
def test_people_who_have_not_taught_in_the_last_year_are_skipped(status):
    person = person_from(banner_row(TENURE_STATUS=status, HAS_TAUGHT_RECENTLY="N"))

    assert skip_reason(person) == "Has not taught in the last year"


def test_tenure_line_faculty_come_in_without_recent_teaching():
    assert skip_reason(person_from(banner_row(TENURE_STATUS="Tenured", HAS_TAUGHT_RECENTLY="N"))) is None


def test_blank_employee_class_is_stored_as_none():
    assert person_from(banner_row(EMPLOYEE_CLASS="  "))["employee_class"] is None


def test_chairs_and_deans_come_in_without_a_tenure_status():
    chair = person_from(banner_row(TENURE_STATUS=None, IS_CHAIR="Y"))
    dean = person_from(banner_row(TENURE_STATUS="Ineligible", IS_DEAN="Y"))

    assert skip_reason(chair) is None
    assert skip_reason(dean) is None


def test_missing_and_too_long_values_are_skipped():
    assert skip_reason(person_from(banner_row(COLLEGE_EMAIL=None))) == "Missing email"
    assert skip_reason(person_from(banner_row(RANK="R" * 31))) == "Rank is too long"
    assert skip_reason(person_from(banner_row(EMPLOYEE_CLASS="E" * 61))) == "Employee class is too long"


def test_people_to_sync_counts_each_skip_reason():
    rows = [
        banner_row(),
        banner_row(BANNER_ID="2", TENURE_STATUS="Ineligible", HAS_TAUGHT_RECENTLY="Y"),
        banner_row(BANNER_ID="3", TENURE_STATUS=None),
        banner_row(BANNER_ID="4", COLLEGE_EMAIL=None),
    ]

    people, skipped = people_to_sync(rows, DIVISIONS)

    assert [person["banner_id"] for person in people] == ["1234567890", "2"]
    assert skipped == {"Has not taught in the last year": 1, "Missing email": 1}
