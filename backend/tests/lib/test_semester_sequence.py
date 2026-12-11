from datetime import date

from app.lib.semester_sequence import (
    academic_year_start,
    academic_year_text,
    fall_starts_on,
    previous_semester,
    semester_dates,
    semester_week_friday,
    term_academic_year,
    term_calendar_year,
    term_label,
)

SEMESTERS = [
    {"academic_year": 2026, "term": "fall", "starts_on": "2026-08-24", "ends_on": "2026-12-11"},
    {"academic_year": 2026, "term": "spring", "starts_on": "2027-01-04", "ends_on": "2027-04-30"},
]


def test_banner_dates_are_used_when_the_semester_is_listed():
    assert semester_dates(SEMESTERS, 2026, "fall") == (date(2026, 8, 24), date(2026, 12, 11))
    assert semester_dates(SEMESTERS, 2027, "spring") == (date(2027, 1, 4), date(2027, 4, 30))


def test_unlisted_semesters_use_the_fallback_dates():
    assert semester_dates(SEMESTERS, 2027, "fall") == (date(2027, 8, 18), date(2027, 12, 15))
    assert semester_dates([], 2026, "spring") == (date(2026, 1, 10), date(2026, 5, 15))


def test_fall_start_follows_banner():
    assert fall_starts_on(SEMESTERS, 2026) == date(2026, 8, 24)
    assert fall_starts_on(None, 2026) == date(2026, 8, 18)


def test_academic_year_starts_in_august():
    assert academic_year_start(2026, 7) == 2025
    assert academic_year_start(2026, 8) == 2026
    assert academic_year_start(2027, 1) == 2026
    assert academic_year_text(2026) == "2026–27"
    assert academic_year_text(2099) == "2099–00"


def test_terms_map_between_academic_and_calendar_years():
    assert term_calendar_year(2026, "fall") == 2026
    assert term_calendar_year(2026, "spring") == 2027
    assert term_academic_year(2026, "fall") == 2026
    assert term_academic_year(2027, "spring") == 2026


def test_term_label_names_the_term_and_calendar_year():
    assert term_label(2027, "spring") == "Spring 2027"
    assert term_label(2026, "fall") == "Fall 2026"


def test_semester_week_friday_counts_from_the_first_friday():
    assert semester_week_friday(date(2026, 8, 17), 1) == date(2026, 8, 21)
    assert semester_week_friday(date(2026, 8, 17), 2) == date(2026, 8, 28)
    assert semester_week_friday(date(2026, 8, 21), 1) == date(2026, 8, 21)
    assert semester_week_friday(date(2026, 8, 22), 1) == date(2026, 8, 28)


def test_previous_semester_steps_back_between_fall_and_spring():
    assert previous_semester(2027, "spring") == (2026, "fall")
    assert previous_semester(2027, "fall") == (2027, "spring")
