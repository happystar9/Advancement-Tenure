"""Faculty needing a FET, by academic year.

With no year picked ("Current") the list is everyone waiting on a FET right now, plus the
faculty whose review falls later in the current academic year (shown as Upcoming). Picking a
year lists everyone up for review that year: every FET review started that year, plus the
tenure-track faculty whose Interim or Tenure semester falls in it and who have no such
review yet. Each row says where it stands.
"""

from datetime import datetime, timezone

from app.lib.people.review_clock import (
    INTERIM_SEMESTER,
    TENURE_SEMESTER,
    review_semester_starts_on,
    review_semester_term,
)
from app.lib.people.tenure_status import is_tenure_track
from app.lib.table.due_fet_rows import NEEDS_FET_STAGE, due_fet_row
from app.lib.semester_sequence import academic_year_text
from app.lib.table.table_format import academic_year_from_date

NEEDS_FET_STATUS = "Needs a FET"
UPCOMING_STATUS = "Upcoming"
FET_ASSIGNED_STATUS = "FET assigned"

REVIEW_KINDS = {
    "interim": {"interim", "advancement_+_interim"},
    "tenure": {"tenure", "advancement_+_tenure"},
}


def review_fet_status(row):
    if row.get("hasFinalDecision"):
        return row.get("fetOutcome") or "Finished"

    if row.get("hasFetTeam"):
        return FET_ASSIGNED_STATUS

    return NEEDS_FET_STATUS


def _review_type(review):
    return review.get("reviewType") or review.get("type")


def _review_kinds_by_faculty(reviews):
    kinds = {}

    for review in reviews:
        faculty_id = str(review.get("facultyId"))

        for kind, types in REVIEW_KINDS.items():
            if _review_type(review) in types:
                kinds.setdefault(faculty_id, set()).add(kind)

    return kinds


def clock_reviews(person, semesters=None):
    """[(review_type, academic year text, starts_on)] for the Interim and Tenure semesters."""
    hired = person.get("employmentStart")
    reduction = person.get("tenureReduction")
    tenure_on = review_semester_starts_on(hired, TENURE_SEMESTER, reduction, semesters)

    if tenure_on is None:
        return []

    interim_on = review_semester_starts_on(hired, INTERIM_SEMESTER, reduction, semesters)
    planned = [("interim", INTERIM_SEMESTER, interim_on), ("tenure", TENURE_SEMESTER, tenure_on)]
    result = []

    for review_type, semester, starts_on in planned:
        if review_type == "interim" and not starts_on < tenure_on:
            continue

        term = review_semester_term(hired, semester, reduction)

        if term is not None:
            result.append((review_type, academic_year_text(term[0]), starts_on))

    return result


def _projected_row(person, review_type, year, starts_on, today):
    is_started = starts_on <= today
    row = due_fet_row(person, review_type, year)

    return {
        **row,
        "id": f"due-{person.get('id')}-{review_type}",
        "status": NEEDS_FET_STATUS if is_started else UPCOMING_STATUS,
        "fetStatus": NEEDS_FET_STATUS if is_started else UPCOMING_STATUS,
        "currentStep": f"Review semester starts {starts_on.isoformat()}.",
        "startsOn": starts_on.isoformat(),
        "isNeedsAction": is_started,
    }


def projected_rows(faculty, reviews, semesters=None, today=None):
    """Tenure-track faculty by the year their Interim or Tenure falls in, when no such review exists."""
    current = (today or datetime.now(timezone.utc)).date()
    kinds = _review_kinds_by_faculty(reviews)
    rows = []

    for person in faculty:
        if not is_tenure_track(person.get("tenureStatus")):
            continue

        had = kinds.get(str(person.get("id")), set())

        for review_type, year, starts_on in clock_reviews(person, semesters):
            if review_type in had or (review_type == "interim" and person.get("hasInterimReview")):
                continue

            rows.append(_projected_row(person, review_type, year, starts_on, current))

    return rows


def current_rows(review_rows, due_rows, projected=(), today=None):
    """Everyone waiting on a FET right now, whatever year their review is for, then anyone
    whose review is still to come this academic year."""
    current_year = academic_year_from_date(today or datetime.now(timezone.utc))
    waiting = [
        {**row, "fetStatus": NEEDS_FET_STATUS}
        for row in [*(row for row in review_rows if row.get("adminStage") == NEEDS_FET_STAGE), *due_rows]
    ]
    listed = {row.get("facultyId") for row in waiting}
    upcoming = [
        row for row in projected
        if row.get("year") == current_year and not row.get("isNeedsAction") and row.get("facultyId") not in listed
    ]

    return [*waiting, *upcoming]


def year_rows(review_rows, projected, year):
    fet_rows = [{**row, "fetStatus": review_fet_status(row)} for row in review_rows if row.get("year") == year]

    return [*fet_rows, *(row for row in projected if row.get("year") == year)]


def year_options(review_rows, projected, today=None):
    current_year = academic_year_from_date(today or datetime.now(timezone.utc))
    years = {row.get("year") for row in [*review_rows, *projected]} | {current_year}

    return sorted(year for year in years if year)
