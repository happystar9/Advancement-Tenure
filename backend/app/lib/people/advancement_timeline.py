from datetime import datetime, timezone

from app.lib.fet_forms.review_deadlines import STEP_DUE_WEEKS
from app.lib.js_values import as_date
from app.lib.people.ranks import INSTRUCTOR, clean_rank
from app.lib.people.review_schedule import INTERIM_SEMESTER
from app.lib.semester_sequence import semester_dates, semester_week_friday, semesters_from, term_label

TIMELINE_STATUSES = {"eligible", "waiting", "pending"}


def _following_term(year, term):
    if term == "fall":
        return year + 1, "spring"

    return year, "fall"


def _semester_week_friday(semesters, year, term, week):
    begin, _ = semester_dates(semesters, year, term)

    return semester_week_friday(begin, week)


def _apply_by(semesters, year, term):
    return _semester_week_friday(semesters, year, term, STEP_DUE_WEEKS["dossierDue"])


def _next_fall(semesters, earliest):
    year = earliest.year

    while _apply_by(semesters, year, "fall") < earliest:
        year += 1

    return year, "fall"


def _interim_term(start):
    for index, term in enumerate(semesters_from(start), start=1):
        if index == INTERIM_SEMESTER:
            return term

    raise ValueError(f"No interim semester after {start}")


def _review_term(rank, start, earliest, semesters):
    """Instructors apply with their interim review; everyone else applies in a fall semester."""
    if clean_rank(rank) == INSTRUCTOR and start:
        year, term = _interim_term(start)

        if _apply_by(semesters, year, term) >= earliest:
            return year, term, True

    year, term = _next_fall(semesters, earliest)

    return year, term, False


def _earliest_application_day(status, eligible_on, applied_on, today):
    if status == "pending":
        return as_date(applied_on) or today

    if status == "waiting":
        return max(today, as_date(eligible_on) or today)

    return today


def _starting_semester(start):
    """The semester a date falls in for display, separate from when the review clock starts."""
    if start.month == 1 or (start.month == 2 and start.day <= 15):
        return start.year, "spring"

    if 8 <= start.month <= 9:
        return start.year, "fall"

    if start.month >= 10:
        return start.year + 1, "spring"

    return start.year, "fall"


def rank_since_label(rank_started_on):
    start = as_date(rank_started_on) if rank_started_on else None

    if start is None:
        return None

    return term_label(*_starting_semester(start))


def advancement_timeline(
    *,
    rank,
    rank_started_on,
    status,
    eligible_on=None,
    applied_on=None,
    today=None,
    semesters=None,
):
    if status not in TIMELINE_STATUSES:
        return None

    current_day = as_date(today) if today else datetime.now(timezone.utc).date()
    start = as_date(rank_started_on) if rank_started_on else None
    earliest = _earliest_application_day(status, eligible_on, applied_on, current_day)
    year, term, is_with_interim = _review_term(rank, start, earliest, semesters)
    _, review_ends_on = semester_dates(semesters, year, term)
    committee_year, committee_term = _following_term(year, term)

    return {
        "applyBy": _apply_by(semesters, year, term).isoformat(),
        "reviewTerm": term_label(year, term),
        "letterBy": _semester_week_friday(semesters, year, term, STEP_DUE_WEEKS["letterDue"]).isoformat(),
        "responsesBy": _semester_week_friday(semesters, year, term, STEP_DUE_WEEKS["responseDue"]).isoformat(),
        "reviewEndsOn": review_ends_on.isoformat(),
        "committeeTerm": term_label(committee_year, committee_term),
        "isWithInterim": is_with_interim,
    }
