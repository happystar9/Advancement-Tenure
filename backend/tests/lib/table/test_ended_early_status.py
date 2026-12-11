from app.lib.dossiers.dossier_walk import final_review_status
from app.lib.fet_teams.team_visibility import without_end_reason
from app.lib.table.table_rows import to_review_table_row
from app.lib.table.table_status import (
    admin_stage,
    at_status,
    faculty_status,
    fet_outcome,
    needs_forwarding,
    review_status,
)

ENDED = {"endedEarlyAt": "2026-11-19T17:00:00Z", "reviewType": "tenure"}


def test_an_ended_review_reads_ended_early_even_when_past_due():
    assert review_status({**ENDED, "dateDue": "2020-01-01"}) == "Ended early by admin"


def test_an_ended_review_shows_ended_early_as_its_outcome():
    assert fet_outcome({**ENDED, "isFetForward": True}) == "Ended early by admin"


def test_the_faculty_table_shows_ended_early_for_the_latest_review():
    assert faculty_status({**ENDED, "fetLeadName": "Thomas Barnes"}) == "Ended early by admin"
    assert at_status({**ENDED, "isAtForward": True}) == "Ended early by admin"


def test_an_ended_review_leaves_the_admin_queues():
    assert admin_stage({**ENDED, "aaStatus": "pending"}) == ""
    assert needs_forwarding({**ENDED, "isFetForward": True}) is False


def test_an_ended_review_row_is_a_past_review():
    row = to_review_table_row({**ENDED, "id": 7, "facultyId": 12}, has_fet=True)

    assert row["hasFinalDecision"] is True
    assert row["isEndedEarly"] is True
    assert row["inReview"] == "Ended early"
    assert row["currentStep"] == "Ended early"


def test_non_admins_never_get_the_end_reason():
    team = {"id": "7", "endedEarlyAt": "2026-11-19T17:00:00Z", "endedEarlyReason": "Resigned"}

    assert without_end_reason(team) == {**team, "endedEarlyReason": None}


def test_the_faculty_walk_shows_an_ended_review_as_ended():
    assert final_review_status({"ended_early_at": "2026-11-19", "fet_forward": True}) == "ended"
