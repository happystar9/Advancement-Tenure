from datetime import date, datetime, timezone

from app.lib.people.faculty_record import (
    built_fields,
    built_notes,
    record_changes,
    record_values,
    tenure_base_year,
    year_labels,
)
from app.lib.people.record_fields import with_tenure_clock


def accepted_changes(body, built, base_year=None, current=None):
    changes, error = record_changes(body, built, base_year, current)

    assert error is None
    assert changes is not None

    return changes


TODAY = datetime(2026, 10, 28, tzinfo=timezone.utc)

FACULTY = {
    "division": "Social and Behavioral Science",
    "department": "Education and Family Studies",
    "tenure_status": "On Track",
    "rank": "Assistant Professor",
    "first_hire_date": date(2021, 8, 16),
    "rank_started_on": date(2024, 7, 1),
    "tenure_awarded_on": date(2027, 7, 1),
}

ADVANCEMENT = {
    "type": "advancement_+_interim",
    "date_started": date(2023, 9, 1),
    "date_due": date(2024, 3, 1),
    "target_rank": "Assistant Professor",
    "fet_forward": True,
    "fet_forward_changed_at": datetime(2024, 2, 10, tzinfo=timezone.utc),
    "pres_approve": True,
    "bot_approve": None,
}

TENURE = {
    "type": "tenure",
    "date_started": date(2026, 8, 20),
    "date_due": date(2027, 3, 1),
    "target_rank": None,
    "fet_forward": True,
    "fet_forward_changed_at": datetime(2026, 10, 1, tzinfo=timezone.utc),
    "pres_approve": None,
    "bot_approve": None,
}


def test_years_run_fifteen_academic_years_from_hire():
    years = year_labels(date(2021, 8, 16), TODAY)

    assert years[0] == "2021-2022"
    assert years[-1] == "2035-2036"
    assert len(years) == 15


def test_spring_hire_starts_on_the_following_fall_clock():
    assert year_labels(date(2024, 4, 15), TODAY)[0] == "2024-2025"


def test_long_serving_faculty_get_rows_through_next_year():
    years = year_labels(date(2000, 8, 20), TODAY)

    assert years[0] == "2000-2001"
    assert years[-1] == "2027-2028"


def test_fields_fill_from_faculty_and_reviews():
    fields = built_fields(FACULTY, [ADVANCEMENT, TENURE])

    assert fields["division"] == "Social and Behavioral Science"
    assert fields["hired"] == "2021-08-16"
    assert fields["rankInstructor"] == "2021"
    assert fields["rankAssistant"] == "2024"
    assert fields["rankAssociate"] == ""
    assert fields["tenureEligible"] == "2027"
    assert fields["tenureReduction"] == ""
    assert fields["tenureAwarded"] == "2027-07-01"
    assert fields["education"] == ""
    assert fields["terminalDegree"] == "No"
    assert "recAssistant" not in fields
    assert "tenureRecommended" not in fields
    assert "currentEmployee" not in fields


def test_non_tenure_track_faculty_have_no_tenure_eligibility():
    fields = built_fields({**FACULTY, "tenure_status": "Ineligible"}, [])

    assert fields["tenureEligible"] == ""
    assert tenure_base_year({**FACULTY, "tenure_status": "Ineligible"}) is None


def test_tenure_clock_waits_for_the_first_fall_after_a_spring_or_late_fall_hire():
    assert tenure_base_year({**FACULTY, "first_hire_date": date(2022, 1, 10)}) == 2028
    assert tenure_base_year({**FACULTY, "first_hire_date": date(2021, 10, 4)}) == 2028
    assert tenure_base_year({**FACULTY, "first_hire_date": date(2021, 8, 16)}) == 2027


def test_notes_use_real_reviews_before_projected_milestones():
    years = year_labels(FACULTY["first_hire_date"], TODAY)
    notes = built_notes(FACULTY, [ADVANCEMENT, TENURE], years)

    assert notes["note:2021-2022"] == ""
    assert notes["note:2023-2024"] == "Advancement + Interim"
    assert notes["note:2026-2027"] == "Tenure"
    assert notes["note:2029-2030"] == "Advancement"
    assert notes["note:2032-2033"] == "Post-tenure review"


def test_non_tenure_track_notes_skip_projections():
    faculty = {**FACULTY, "tenure_status": "Ineligible"}
    notes = built_notes(faculty, [], year_labels(faculty["first_hire_date"], TODAY))

    assert set(notes.values()) == {""}


def test_admin_edits_replace_built_values():
    values = record_values({"hired": "2021", "education": ""}, {"education": "M.Ed - GCU"})

    assert values == {"hired": "2021", "education": "M.Ed - GCU"}


def test_changes_split_into_saves_and_resets():
    built = {"hired": "2021-08-16", "education": "", "sabbaticalStart": ""}
    body = {"fields": {"hired": "2021-08-16", "education": " M.Ed - GCU ", "sabbaticalStart": None}}
    changes = accepted_changes(body, built)

    assert changes == {
        "upserts": {"education": "M.Ed - GCU"},
        "deletes": ["sabbaticalStart"],
        "faculty": {},
        "hasTerminalDegree": None,
    }


def test_banner_backed_edits_change_faculty_columns():
    built = {"hired": "2021-08-16", "department": "English", "tenureAwarded": "2027-07-01"}
    body = {"fields": {"hired": "2020-08-17", "department": " History ", "tenureAwarded": None}}
    changes = accepted_changes(body, built)

    assert changes["faculty"] == {
        "first_hire_date": "2020-08-17",
        "department": "History",
        "tenure_awarded_on": "",
    }
    assert changes["upserts"] == {}
    assert changes["deletes"] == []


def test_rank_and_rank_start_date_show_from_the_faculty_row():
    fields = built_fields(FACULTY, [])

    assert fields["rank"] == "Assistant Professor"
    assert fields["rankStartedOn"] == "2024-07-01"


def test_rank_edits_change_faculty_columns():
    built = {"rank": "", "rankStartedOn": ""}
    body = {"fields": {"rank": "Associate Professor", "rankStartedOn": "2019-08-19"}}
    changes = accepted_changes(body, built)

    assert changes["faculty"] == {"rank": "Associate Professor", "rank_started_on": "2019-08-19"}
    assert changes["upserts"] == {}


def test_rank_must_be_a_known_rank():
    error = record_changes({"fields": {"rank": "Dean"}}, {"rank": ""})[1]

    assert error is not None
    assert error.startswith("rank must be one of")


def test_rank_start_date_must_be_a_real_date():
    error = record_changes({"fields": {"rankStartedOn": "2019"}}, {"rankStartedOn": ""})[1]

    assert error == "rankStartedOn must be a date (YYYY-MM-DD)"


def test_banner_backed_dates_must_be_real_dates():
    built = {"hired": "2021-08-16"}

    assert record_changes({"fields": {"hired": "2021"}}, built)[1] == "hired must be a date (YYYY-MM-DD)"
    assert record_changes({"fields": {"hired": "2021-02-30"}}, built)[1] == "hired must be a date (YYYY-MM-DD)"


def test_sheet_edits_never_hide_banner_backed_values():
    values = record_values({"hired": "2021-08-16"}, {"hired": "2019"})

    assert values == {"hired": "2021-08-16"}


def test_changes_reject_unknown_fields_and_bad_values():
    built = {"hired": "2021"}

    assert record_changes({"fields": {"salary": "1"}}, built)[1] == "Unknown record field: salary"
    assert record_changes({"fields": {"hired": 2021}}, built)[1] == "hired must be text or null"
    assert record_changes({"fields": {}}, built)[1] == "fields must be a non-empty object"
    assert record_changes({"fields": {"hired": "x" * 2001}}, built)[1] == "hired is longer than 2000 characters"


def test_terminal_degree_shows_yes_from_faculty_row():
    fields = built_fields({**FACULTY, "has_terminal_degree": True}, [])

    assert fields["terminalDegree"] == "Yes"


def test_terminal_degree_edit_sets_faculty_flag_without_sheet_override():
    built = {"terminalDegree": "No"}
    changes = accepted_changes({"fields": {"terminalDegree": "Yes"}}, built)

    assert changes["hasTerminalDegree"] is True
    assert changes["upserts"] == {}
    assert changes["faculty"] == {}


def test_terminal_degree_unchanged_writes_nothing():
    changes = accepted_changes({"fields": {"terminalDegree": "Yes"}}, {"terminalDegree": "Yes"})

    assert changes["hasTerminalDegree"] is None


def test_terminal_degree_must_be_yes_or_no():
    built = {"terminalDegree": "No"}

    assert record_changes({"fields": {"terminalDegree": "maybe"}}, built)[1] == "terminalDegree must be Yes or No"
    assert record_changes({"fields": {"terminalDegree": None}}, built)[1] == "terminalDegree must be Yes or No"


def test_sheet_edits_never_hide_terminal_degree():
    values = record_values({"terminalDegree": "No"}, {"terminalDegree": "Yes"})

    assert values == {"terminalDegree": "No"}


CLOCK_BUILT = {"tenureEligible": "2027", "tenureReduction": "", "leaveStart": "", "leaveEnd": "", "retiredOn": ""}


def test_eligibility_is_start_plus_six_minus_reduction():
    values = with_tenure_clock({"tenureEligible": "2027", "tenureReduction": "2"}, 2027)

    assert values["tenureEligible"] == "2025"


def test_eligibility_without_reduction_is_start_plus_six():
    assert with_tenure_clock({"tenureEligible": "2027", "tenureReduction": ""}, 2027)["tenureEligible"] == "2027"


def test_reduction_edit_saves_whole_years():
    changes = accepted_changes({"fields": {"tenureReduction": "1"}}, CLOCK_BUILT, 2027)

    assert changes["upserts"] == {"tenureReduction": "1"}


def test_reduction_of_zero_clears_the_edit():
    changes = accepted_changes({"fields": {"tenureReduction": "0"}}, CLOCK_BUILT, 2027)

    assert changes["deletes"] == ["tenureReduction"]


def test_reduction_must_be_whole_years_in_range():
    expected = "tenureReduction must be a whole number of years from 0 to 5"

    assert record_changes({"fields": {"tenureReduction": "1.5"}}, CLOCK_BUILT, 2027)[1] == expected
    assert record_changes({"fields": {"tenureReduction": "6"}}, CLOCK_BUILT, 2027)[1] == expected


def test_hand_entered_eligibility_saves_as_reduction():
    changes = accepted_changes({"fields": {"tenureEligible": "2025"}}, CLOCK_BUILT, 2027)

    assert changes["upserts"] == {"tenureReduction": "2"}
    assert changes["deletes"] == ["tenureEligible"]


def test_clearing_eligibility_resets_the_clock():
    changes = accepted_changes({"fields": {"tenureEligible": ""}}, CLOCK_BUILT, 2027)

    assert changes["upserts"] == {}
    assert sorted(changes["deletes"]) == ["tenureEligible", "tenureReduction"]


def test_eligibility_must_fit_the_reduction_range():
    built = CLOCK_BUILT

    assert record_changes({"fields": {"tenureEligible": "2028"}}, built, 2027)[1] == (
        "tenureEligible must be between 2022 and 2027"
    )
    assert record_changes({"fields": {"tenureEligible": "27"}}, built, 2027)[1] == (
        "tenureEligible must be a four-digit year"
    )


def test_eligibility_and_reduction_must_agree():
    body = {"fields": {"tenureEligible": "2025", "tenureReduction": "1"}}

    assert record_changes(body, CLOCK_BUILT, 2027)[1] == "tenureEligible and tenureReduction disagree"


def test_eligibility_off_the_tenure_clock_is_a_plain_year():
    changes = accepted_changes({"fields": {"tenureEligible": "2030"}}, {"tenureEligible": ""})

    assert changes["upserts"] == {"tenureEligible": "2030"}


def test_leave_and_retire_dates_must_be_real_dates():
    assert record_changes({"fields": {"retiredOn": "2030"}}, CLOCK_BUILT, 2027)[1] == (
        "retiredOn must be a date (YYYY-MM-DD)"
    )

    changes = accepted_changes({"fields": {"retiredOn": "2030-05-01"}}, CLOCK_BUILT, 2027)

    assert changes["upserts"] == {"retiredOn": "2030-05-01"}


def test_leave_end_cannot_come_before_start():
    current = {"leaveStart": "2025-01-10", "leaveEnd": ""}
    body = {"fields": {"leaveEnd": "2024-12-01"}}

    assert record_changes(body, CLOCK_BUILT, 2027, current)[1] == "leaveEnd must be on or after leaveStart"
