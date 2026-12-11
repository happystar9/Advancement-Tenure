from datetime import date

from app.lib.table.table_rows import (
    academic_year_from_date,
    at_status,
    faculty_status,
    faculty_track,
    needs_fet_team,
    to_faculty_table_row,
    to_review_table_row,
)


def test_academic_year_from_date_uses_august_as_the_start_of_the_academic_year():
    assert academic_year_from_date("2026-01-13") == "2025–26"
    assert academic_year_from_date("2026-09-15") == "2026–27"


def test_faculty_track_maps_tenure_status_into_a_track_label():
    assert faculty_track("Tenured") == "Tenured"
    assert faculty_track("On Track") == "Tenure-track"
    assert faculty_track("Ineligible") == "Not tenure-track"
    assert faculty_track(None) == "Not tenure-track"


def test_faculty_track_shows_the_banner_employee_class_for_adjuncts_and_staff():
    assert faculty_track("Ineligible", "Adjunct Faculty") == "Adjunct Faculty"
    assert faculty_track(None, "Staff") == "Staff"
    assert faculty_track("Tenured", "Full-time Faculty") == "Tenured"


def test_faculty_status_names_the_current_review_stage():
    assert faculty_status(None) == "Building dossier"
    assert faculty_status({"fetLeadName": "Pat Holt"}) == "In FET"
    assert faculty_status({"fetLeadName": "Pat Holt", "isFetForward": True}) == "In A&T"
    assert faculty_status({"isFetForward": True, "isAtForward": True}) == "With Provost"
    assert faculty_status({"isAtForward": True, "isProvostForward": True}) == "With President"


def test_interim_completes_at_president_while_advancement_plus_interim_goes_to_board():
    assert faculty_status({
        "type": "interim",
        "isProvostForward": True,
        "isPresApprove": True,
    }) == "Complete"
    assert faculty_status({
        "type": "advancement_+_interim",
        "isProvostForward": True,
        "isPresApprove": True,
    }) == "With Board"
    assert at_status({
        "type": "interim",
        "isAtForward": True,
        "isProvostForward": True,
        "isPresApprove": True,
    }) == "Complete"
    assert at_status({
        "type": "advancement_+_interim",
        "isAtForward": True,
        "isProvostForward": True,
        "isPresApprove": True,
    }) == "Board"


def test_needs_fet_team_is_true_for_advancement_or_tenure_without_a_fet_roster():
    assert needs_fet_team({"type": "advancement"}) is True
    assert needs_fet_team({"type": "tenure", "fetLeadName": "Pat Holt"}) is False
    assert needs_fet_team({"type": "interim"}) is True
    assert needs_fet_team({"type": "advancement_+_interim"}) is True
    assert needs_fet_team({"type": "annual"}) is False


def test_to_faculty_table_row_flags_faculty_who_still_need_a_fet_team():
    row = to_faculty_table_row(
        {
            "id": 12,
            "firstName": "Jane",
            "lastName": "Doe",
            "department": "English",
            "division": "Humanities",
            "rank": "Assistant Professor",
            "tenureStatus": "On Track",
            "latestReview": {
                "id": 6,
                "type": "advancement",
                "targetRank": "Associate Professor",
                "dateStarted": "2026-09-08",
                "dateDue": "2026-11-15",
            },
        }
    )

    assert row["isNeedsFet"] is True
    assert row["queue"] == "Needs evaluation team"
    assert row["nextStep"] == "Create Faculty Evaluation Team"
    assert row["reviewType"] == "Advancement"
    assert row["reviewTypeLabel"] == "Advancement to Associate Professor"
    assert row["targetRank"] == "Associate Professor"


def test_at_status_is_blank_until_the_fet_sends_the_packet_to_at():
    assert at_status(None) == "—"
    assert at_status({"fetLeadName": "Pat Holt"}) == "—"
    assert at_status({"isFetForward": True}) == "In A&T"
    assert at_status({"isFetForward": True, "isAtForward": True}) == "Provost"
    assert at_status({"isAtForward": True, "isProvostForward": True}) == "President"


def test_faculty_list_distinguishes_unanswered_from_declined_preference():
    for choice, label in ((None, "Not indicated"), (False, "Not applying"), (True, "Opted in")):
        row = to_faculty_table_row({"id": 12, "rank": "Assistant Professor", "wantsAdvancement": choice})
        assert row["advancementPreference"] == label


def test_faculty_table_row_groups_tenured_and_on_track_as_tenure_track():
    def group_for(tenure_status):
        return to_faculty_table_row({"id": 1, "tenureStatus": tenure_status})["trackGroup"]

    assert group_for("Tenured") == "tenure-track"
    assert group_for("On Track") == "tenure-track"
    assert group_for("Ineligible") == "non-tenure-track"
    assert group_for(None) == "non-tenure-track"


def test_letter_response_row_uses_the_week_ten_response_due_date():
    item = {
        "id": 1,
        "letterSentAt": "2026-09-01T12:00:00Z",
        "deadlines": {"responseDue": "2026-10-30"},
    }

    row = to_review_table_row(item, is_letter_response=True, today=date(2026, 10, 30))

    assert row["due"] == "2026-10-30"
    assert row["isDueOverdue"] is False


def test_letter_response_row_is_overdue_the_day_after_the_week_ten_date():
    item = {
        "id": 1,
        "letterSentAt": "2026-09-01T12:00:00Z",
        "deadlines": {"responseDue": "2026-10-30"},
    }

    row = to_review_table_row(item, is_letter_response=True, today=date(2026, 10, 31))

    assert row["isDueOverdue"] is True


def test_letter_response_row_has_no_response_due_before_the_letter_is_shared():
    item = {"id": 1, "dateDue": "2026-12-11", "deadlines": {"responseDue": "2026-10-30"}}

    row = to_review_table_row(item, is_letter_response=True)

    assert row["due"] == "2026-12-11"
