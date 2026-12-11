from datetime import date

import pytest

from app.lib.banner.faculty_overrides import missing_rank_view, parse_rank_body


def test_view_labels_offices_and_keeps_the_banner_job_title():
    view = missing_rank_view({
        "id": 4,
        "banner_id": "900100",
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada@snow.edu",
        "department": "Mathematics",
        "division": "Natural Sciences",
        "tenure_status": None,
        "offices": ["division_dean"],
        "banner_job_title": "Associate Professor, Dean",
        "rank": None,
        "rank_started_on": date(2021, 8, 18),
    })

    assert view["facultyId"] == 4
    assert view["personName"] == "Ada Lovelace"
    assert view["offices"] == ["Dean"]
    assert view["tenureStatus"] == ""
    assert view["bannerJobTitle"] == "Associate Professor, Dean"
    assert view["rankStartedOn"] == "2021-08-18"
    assert view["rank"] == ""


def test_view_blanks_a_missing_job_title_and_start_date():
    view = missing_rank_view({"id": 4, "first_name": "Ada", "last_name": "Lovelace", "offices": None})

    assert view["bannerJobTitle"] == ""
    assert view["offices"] == []
    assert view["rankStartedOn"] == ""


TODAY = date(2026, 11, 9)


def parse(body):
    return parse_rank_body(body, today=TODAY)


def test_parse_accepts_a_known_rank_and_start_date():
    choice, error = parse({"facultyId": 4, "rank": " Associate Professor ", "rankStartedOn": "2021-08-18"})

    assert error is None
    assert choice == {"faculty_id": 4, "rank": "Associate Professor", "rank_started_on": date(2021, 8, 18)}


@pytest.mark.parametrize("body", [
    {"rank": "Professor"},
    {"facultyId": "4", "rank": "Professor"},
    {"facultyId": True, "rank": "Professor"},
    {"facultyId": 0, "rank": "Professor"},
    None,
])
def test_parse_needs_a_faculty_id(body):
    assert parse(body)[1] == "Send a facultyId"


def test_parse_rejects_an_unknown_rank():
    error = parse({"facultyId": 4, "rank": "Dean", "rankStartedOn": "2021-08-18"})[1]

    assert error is not None
    assert error.startswith("Rank must be one of")


@pytest.mark.parametrize("value", [None, "", "8/18/2021", "20210818", "2021-02-30"])
def test_parse_needs_a_real_start_date(value):
    assert parse({"facultyId": 4, "rank": "Professor", "rankStartedOn": value})[1] == (
        "Send a rank start date as YYYY-MM-DD"
    )


def test_parse_rejects_a_future_start_date():
    error = parse({"facultyId": 4, "rank": "Professor", "rankStartedOn": "2026-11-10"})[1]

    assert error == "The rank start date cannot be in the future"
