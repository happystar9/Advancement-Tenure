import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_teams import validate_fet_team
from app.lib.fet_teams.validate_fet_team import (
    actor_ids,
    parse_due_date,
    parse_review_type,
    require_candidate,
    validate_fet_assignment,
)


def test_actor_ids_record_staff_separately_from_faculty():
    assert actor_ids({"id": 3, "isStaff": True}) == {"facultyId": None, "staffId": 3}
    assert actor_ids({"id": 8}) == {"facultyId": 8, "staffId": None}


def test_parse_due_date_accepts_a_calendar_date():
    assert parse_due_date("2026-11-15") == "2026-11-15"
    assert parse_due_date("2026-13-01") is None
    assert parse_due_date("November 15") is None


def test_parse_review_type_accepts_advancement_and_tenure():
    assert parse_review_type("advancement") == "advancement"
    assert parse_review_type("Tenure") == "tenure"
    assert parse_review_type("Five-year") is None
    assert parse_review_type("annual") is None


def test_parse_review_type_accepts_interim_and_advancement_plus_interim():
    assert parse_review_type("Interim") == "interim"
    assert parse_review_type("Advancement + Interim") == "advancement_+_interim"
    assert parse_review_type("advancement_+_tenure") == "advancement_+_tenure"


def test_validate_fet_assignment_requires_a_tenured_lead_on_the_selected_roster():
    tenured_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science"}
    member = {"id": 1, "tenureStatus": "On Track"}

    assert (
        validate_fet_assignment(
            candidate_id=12,
            candidate_division="Science",
            lead={"id": 1, "tenureStatus": "On Track"},
            members=[member],
            due_date="2026-11-15",
        )
        == "FET lead must be tenured"
    )

    assert (
        validate_fet_assignment(
            candidate_id=12,
            candidate_division="Science",
            lead=tenured_lead,
            members=[tenured_lead, member],
            due_date="2026-11-15",
        )
        is None
    )


def test_validate_fet_assignment_rejects_putting_the_candidate_on_their_own_team():
    tenured_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science"}

    assert (
        validate_fet_assignment(
            candidate_id=4,
            candidate_division="Science",
            lead=tenured_lead,
            members=[tenured_lead],
            due_date="2026-11-15",
        )
        == "The faculty under review cannot serve on their own FET"
    )


def test_validate_fet_assignment_rejects_a_member_who_left_the_college():
    tenured_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science"}
    departed = {"id": 7, "name": "Dana Reed", "tenureStatus": "Tenured", "leftOn": "2026-12-01"}

    assert (
        validate_fet_assignment(
            candidate_id=12,
            candidate_division="Science",
            lead=tenured_lead,
            members=[tenured_lead, departed],
            due_date="2026-11-15",
        )
        == "Dana Reed has left the college. Replace them on the team"
    )


def test_validate_fet_assignment_rejects_adjunct_and_staff_members():
    tenured_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science"}
    adjunct = {"id": 7, "tenureStatus": "Ineligible"}

    assert (
        validate_fet_assignment(
            candidate_id=12,
            candidate_division="Science",
            lead=tenured_lead,
            members=[tenured_lead, adjunct],
            due_date="2026-11-15",
        )
        == "FET members must be tenured or tenure-track faculty"
    )


def assignment_error(lead, candidate_division: str | None = "Science"):
    return validate_fet_assignment(
        candidate_id=12,
        candidate_division=candidate_division,
        lead=lead,
        members=[lead],
        due_date="2026-11-15",
    )


def test_validate_fet_assignment_requires_the_lead_from_the_candidates_division():
    outside_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Humanities"}

    assert assignment_error(outside_lead) == "FET lead must be from the candidate's division"
    assert assignment_error({**outside_lead, "division": None}, None) == "FET lead must be from the candidate's division"


def test_validate_fet_assignment_rejects_an_atc_member_as_lead():
    atc_lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science", "isAtcMember": True}

    assert assignment_error(atc_lead) == "An A&T committee member cannot be the FET lead"
    assert assignment_error({**atc_lead, "isAtcMember": False}) is None


def test_a_new_team_needs_three_members_but_an_edit_can_have_two():
    lead = {"id": 4, "tenureStatus": "Tenured", "division": "Science"}
    member = {"id": 5, "tenureStatus": "Tenured", "division": "History"}
    two = {"candidate_id": 12, "candidate_division": "Science", "lead": lead, "members": [lead, member], "due_date": "2026-11-15"}

    assert validate_fet_assignment(**two, min_members=3) == "A FET needs at least 3 members"
    assert validate_fet_assignment(**two, min_members=2) is None
    assert validate_fet_assignment(**{**two, "members": [lead]}, min_members=2) == "A FET needs at least 2 members"


def candidate_lookup(monkeypatch, employee_class):
    candidate = {"id": 12, "division": "Science", "employeeClass": employee_class}
    monkeypatch.setattr(validate_fet_team, "find_faculty_by_id", AsyncMock(return_value=candidate))

    return candidate


def test_require_candidate_rejects_an_adjunct(monkeypatch):
    candidate_lookup(monkeypatch, "Adjunct Employees")

    with pytest.raises(HttpError) as error:
        asyncio.run(require_candidate(12, {"isGlobal": True}))

    assert error.value.status_code == 400


def test_require_candidate_accepts_full_time_faculty(monkeypatch):
    candidate = candidate_lookup(monkeypatch, "Full-time Faculty")

    assert asyncio.run(require_candidate(12, {"division": "Science"})) == candidate
