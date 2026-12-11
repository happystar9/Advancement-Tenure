from datetime import date

import pytest

from app.lib.fet_forms.review_deadlines import friday_of_week, review_deadlines, semester_of

SEMESTERS = [
    {"academic_year": 2026, "term": "fall", "starts_on": date(2026, 8, 17)},
    {"academic_year": 2026, "term": "spring", "starts_on": date(2027, 1, 11)},
]


def test_a_fall_packet_date_sets_every_deadline_from_the_fall_calendar():
    assert review_deadlines({"review_type": "advancement", "date_due": "2026-12-04"}, SEMESTERS) == {
        "dossierDue": "2026-08-28",
        "observationDue": None,
        "comprehensiveDue": None,
        "letterDue": "2026-10-09",
        "responseDue": "2026-10-23",
        "packetDue": "2026-12-04",
        "atcStartsOn": "2027-01-11",
    }


@pytest.mark.parametrize("review_type", ["advancement", "tenure", "interim", "advancement_+_tenure", "advancement_+_interim"])
def test_every_fet_review_type_follows_the_packet_date_semester(review_type):
    deadlines = review_deadlines({"type": review_type, "date_due": "2027-04-30"}, SEMESTERS)
    assert deadlines["dossierDue"] == "2027-01-22"
    assert deadlines["letterDue"] == "2027-03-05"
    assert deadlines["responseDue"] == "2027-03-19"
    assert deadlines["packetDue"] == "2027-04-30"
    assert deadlines["atcStartsOn"] is None


def test_the_packet_date_is_kept_exactly_as_chosen():
    deadlines = review_deadlines({"type": "interim", "date_due": "2027-04-29"}, SEMESTERS)
    assert deadlines["packetDue"] == "2027-04-29"
    assert deadlines["letterDue"] == "2027-03-05"
    assert deadlines["dossierDue"] == "2027-01-22"


def test_an_overdue_interim_on_the_clock_is_not_overdue_once_the_fet_sets_a_date():
    deadlines = review_deadlines({
        "type": "interim",
        "date_due": "2027-04-29",
        "date_started": "2026-12-02",
        "employment_start_date": "2023-08-01",
    }, SEMESTERS)
    assert deadlines["dossierDue"] == "2027-01-22"


def test_a_packet_date_in_a_break_uses_the_semester_that_just_ended():
    deadlines = review_deadlines({"type": "tenure", "date_due": "2026-12-28"}, SEMESTERS)
    assert deadlines["dossierDue"] == "2026-08-28"
    assert deadlines["packetDue"] == "2026-12-28"


def test_semester_of_picks_the_latest_semester_started_by_that_day():
    assert (semester_of(date(2027, 1, 11), SEMESTERS) or {}).get("term") == "spring"
    assert (semester_of(date(2027, 1, 10), SEMESTERS) or {}).get("term") == "fall"
    assert semester_of(date(2026, 8, 1), SEMESTERS) is None
    assert semester_of(None, SEMESTERS) is None


def test_no_calendar_keeps_only_the_packet_date():
    deadlines = review_deadlines({"type": "tenure", "date_due": "2026-05-01"}, SEMESTERS)
    assert deadlines["packetDue"] == "2026-05-01"
    assert deadlines["dossierDue"] is None
    assert deadlines["letterDue"] is None


def test_no_review_has_no_deadlines():
    assert all(value is None for value in review_deadlines(None, SEMESTERS).values())


def test_annual_reviews_get_no_fet_calendar():
    deadlines = review_deadlines({"type": "annual", "date_due": "2027-04-30"}, SEMESTERS)
    assert deadlines["dossierDue"] is None
    assert deadlines["letterDue"] is None


def test_friday_of_week_counts_semester_weeks():
    semester = {"starts_on": date(2026, 8, 17)}
    assert friday_of_week(semester, 1) == "2026-08-21"
    assert friday_of_week(semester, 6) == "2026-09-25"
    assert friday_of_week(semester, 8) == "2026-10-09"
    assert friday_of_week(semester, 16) == "2026-12-04"
    assert friday_of_week(semester, 17) is None
    assert friday_of_week(semester, 0) is None


def test_admin_extension_replaces_the_calendar_dossier_deadline():
    deadlines = review_deadlines({
        "type": "tenure", "date_due": "2027-04-30", "due_extended_to": "2027-02-05",
    }, SEMESTERS)
    assert deadlines["dossierDue"] == "2027-02-05"


def test_admin_step_extensions_replace_their_deadlines():
    deadlines = review_deadlines({
        "type": "advancement",
        "date_due": "2026-12-04",
        "letter_due_extended_to": date(2026, 10, 16),
        "response_due_extended_to": date(2026, 10, 30),
        "packet_due_extended_to": date(2026, 12, 11),
    }, SEMESTERS)
    assert deadlines["letterDue"] == "2026-10-16"
    assert deadlines["responseDue"] == "2026-10-30"
    assert deadlines["packetDue"] == "2026-12-11"
    assert deadlines["dossierDue"] == "2026-08-28"


def test_mapped_extensions_replace_their_deadlines():
    deadlines = review_deadlines({
        "type": "advancement",
        "dateDue": "2026-12-04",
        "dueExtensions": {"packetDue": date(2026, 12, 11)},
    }, SEMESTERS)
    assert deadlines["packetDue"] == "2026-12-11"
    assert deadlines["letterDue"] == "2026-10-09"


def test_step_extensions_apply_without_a_calendar():
    deadlines = review_deadlines({
        "type": "tenure", "date_due": "2027-04-30", "letter_due_extended_to": "2027-03-12",
    }, [])
    assert deadlines["letterDue"] == "2027-03-12"
    assert deadlines["packetDue"] == "2027-04-30"
    assert deadlines["responseDue"] is None


def test_a_letter_shared_early_keeps_the_week_10_response_date():
    deadlines = review_deadlines({
        "type": "advancement", "date_due": "2026-12-04", "lor_sent_at": "2026-09-01T18:00:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-10-23"


def test_a_letter_shared_late_gets_14_days_to_respond():
    deadlines = review_deadlines({
        "type": "advancement", "date_due": "2026-12-04", "lor_sent_at": "2026-10-20T18:00:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-11-03"


def test_the_response_window_counts_from_the_school_day_the_letter_was_shared():
    # 11:30 pm in Utah on Oct 20 is already Oct 21 in UTC.
    deadlines = review_deadlines({
        "type": "advancement", "date_due": "2026-12-04", "lorSentAt": "2026-10-21T05:30:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-11-03"


def test_a_table_row_share_date_moves_the_response_date():
    deadlines = review_deadlines({
        "type": "advancement", "dateDue": "2026-12-04", "letterSentAt": "2026-11-01T18:00:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-11-15"


def test_an_admin_extension_cannot_cut_the_response_window_short():
    deadlines = review_deadlines({
        "type": "advancement",
        "date_due": "2026-12-04",
        "response_due_extended_to": date(2026, 10, 30),
        "lor_sent_at": "2026-10-28T18:00:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-11-11"


def test_no_calendar_counts_the_response_window_from_the_share_date():
    deadlines = review_deadlines({
        "type": "tenure", "date_due": "2026-05-01", "lor_sent_at": "2026-04-01T18:00:00Z",
    }, SEMESTERS)
    assert deadlines["responseDue"] == "2026-04-15"
