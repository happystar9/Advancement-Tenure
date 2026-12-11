from datetime import date

import pytest

from app.lib.people.scheduled_dossier_due import scheduled_dossier_due

TODAY = date(2026, 11, 18)
SEMESTERS = [
    {"academic_year": 2026, "term": "fall", "starts_on": "2026-08-24", "ends_on": "2026-12-18"},
    {"academic_year": 2026, "term": "spring", "starts_on": "2027-01-06", "ends_on": "2027-05-07"},
    {"academic_year": 2027, "term": "fall", "starts_on": "2027-08-23", "ends_on": "2027-12-17"},
]


@pytest.mark.parametrize("person, expected", [
    (
        {"employmentStart": "2024-08-15", "tenureStatus": "On Track", "rank": "Instructor"},
        {"label": "Tenure review", "date": "2029-01-19", "isOverdue": False},
    ),
    (
        {"employmentStart": "2026-01-10", "tenureStatus": "On Track", "rank": "Instructor", "wantsAdvancement": True},
        {"label": "Interim review", "date": "2028-01-21", "isOverdue": False},
    ),
    (
        {
            "employmentStart": "2020-08-15",
            "rankStartedOn": "2022-08-15",
            "tenureStatus": "Tenured",
            "rank": "Assistant Professor",
            "wantsAdvancement": True,
        },
        {"label": "Rank advancement", "date": "2027-09-03", "isOverdue": False},
    ),
    (
        {
            "employmentStart": "2018-08-15",
            "rankStartedOn": "2019-08-15",
            "tenureStatus": "Tenured",
            "rank": "Associate Professor",
            "wantsAdvancement": True,
        },
        {"label": "Rank advancement", "date": "2029-08-31", "isOverdue": False},
    ),
    (
        {"employmentStart": "2010-08-15", "tenureStatus": "Tenured", "rank": "Professor", "wantsAdvancement": True},
        {"label": "", "date": "", "isOverdue": False},
    ),
    ({"tenureStatus": "On Track"}, {"label": "", "date": "", "isOverdue": False}),
])
def test_scheduled_dossier_due_picks_the_soonest_upcoming_review(person, expected):
    assert scheduled_dossier_due(person, SEMESTERS, TODAY) == expected


def test_terminal_degree_shortens_associate_advancement():
    person = {
        "employmentStart": "2018-08-15",
        "rankStartedOn": "2019-08-15",
        "tenureStatus": "Tenured",
        "rank": "Associate Professor",
        "wantsAdvancement": True,
        "hasTerminalDegree": True,
    }

    assert scheduled_dossier_due(person, SEMESTERS, TODAY) == {"label": "Rank advancement", "date": "2027-09-03", "isOverdue": False}


def test_promoted_assistant_advancement_is_due_from_the_rank_start():
    # Hired fall 2016 as an Instructor, Assistant from fall 2022: semester 10 in rank is spring 2027.
    person = {
        "employmentStart": "2016-08-15",
        "rankStartedOn": "2022-08-15",
        "tenureStatus": "On Track",
        "rank": "Assistant Professor",
        "wantsAdvancement": True,
    }

    assert scheduled_dossier_due(person, SEMESTERS, TODAY) == {"label": "Rank advancement", "date": "2027-01-15", "isOverdue": False}


def test_advancement_needs_an_opt_in():
    person = {"employmentStart": "2020-08-15", "tenureStatus": "Tenured", "rank": "Assistant Professor"}

    assert scheduled_dossier_due(person, SEMESTERS, TODAY) == {"label": "", "date": "", "isOverdue": False}


def test_october_hire_counts_from_the_next_fall():
    october = {"employmentStart": "2024-10-01", "tenureStatus": "On Track", "rank": "Instructor"}
    next_fall = {"employmentStart": "2025-08-15", "tenureStatus": "On Track", "rank": "Instructor"}

    assert scheduled_dossier_due(october, SEMESTERS, TODAY) == scheduled_dossier_due(next_fall, SEMESTERS, TODAY)
    assert scheduled_dossier_due(october, SEMESTERS, TODAY) == {"label": "Interim review", "date": "2027-01-15", "isOverdue": False}
