"""The tenure clock that times Interim and Tenure reviews, counted in semesters.

Semester 1 is the first fall on or after the hire date, so a spring hire (or a hire after
fall has started) waits for the next fall. The FET reviews Interim in semester 4 and Tenure
in semester 10. Each year of tenure reduction moves both reviews two semesters earlier.
"""

from app.lib.js_values import parse_js_date
from app.lib.people.record_fields import clean_reduction, reduction_error
from app.lib.semester_sequence import first_semester, semester_dates, term_calendar_year

INTERIM_SEMESTER = 4
TENURE_SEMESTER = 10
SEMESTERS_PER_YEAR = 2


def reduction_years(text):
    reduction = clean_reduction(None if text is None else str(text))

    return 0 if not reduction or reduction_error(reduction) else int(reduction)


def clock_fall_year(employment_start):
    parsed = parse_js_date(employment_start)

    if parsed is None:
        return None

    year, _term = first_semester(parsed.date())

    return year


def reduced_semester(number, reduction=None):
    return max(number - SEMESTERS_PER_YEAR * reduction_years(reduction), 1)


def clock_semester_term(employment_start, number):
    """(academic_year, term) of the nth clock semester; academic_year is the fall year."""
    clock_year = clock_fall_year(employment_start)

    if clock_year is None:
        return None

    offset = max(number, 1) - 1

    return clock_year + offset // SEMESTERS_PER_YEAR, "fall" if offset % SEMESTERS_PER_YEAR == 0 else "spring"


def review_semester_term(employment_start, number, reduction=None):
    return clock_semester_term(employment_start, reduced_semester(number, reduction))


def review_semester_starts_on(employment_start, number, reduction=None, semesters=None):
    """Start date of the review's semester: Banner's date, else the fallback."""
    term = review_semester_term(employment_start, number, reduction)

    if term is None:
        return None

    academic_year, name = term

    return semester_dates(semesters, term_calendar_year(academic_year, name), name)[0]
