"""Where a tenure-track faculty member stands on the tenure clock, for pages that explain what comes next."""

from datetime import datetime

from app.lib.people.review_clock import TENURE_SEMESTER, review_semester_starts_on
from app.lib.people.review_schedule import interim_semester, tenure_semester
from app.lib.people.tenure_status import is_tenure_track
from app.lib.school_zone import SCHOOL_ZONE
from app.lib.semester_sequence import term_label
from app.lib.table.review_eligibility import needs_interim_review


def _label(semester):
    return term_label(*semester) if semester else None


def is_interim_ahead(person, today, semesters=None):
    """Interim is still the next review until Tenure's semester starts, unless one exists or a reduction removed it."""
    if person.get("hasInterimReview") or not is_tenure_track(person.get("tenureStatus")):
        return False

    tenure_on = review_semester_starts_on(
        person.get("employmentStart"), TENURE_SEMESTER, person.get("tenureReduction"), semesters,
    )

    if tenure_on is None:
        return True

    return interim_semester(person) is not None and today < tenure_on


def tenure_clock_summary(person, semesters=None, today=None):
    current_day = today or datetime.now(SCHOOL_ZONE).date()

    return {
        "needsInterim": needs_interim_review(
            person.get("tenureStatus"),
            person.get("employmentStart"),
            has_interim_review=person.get("hasInterimReview"),
            today=current_day,
            semesters=semesters,
            tenure_reduction=person.get("tenureReduction"),
        ),
        "isInterimAhead": is_interim_ahead(person, current_day, semesters),
        "interimSemester": _label(interim_semester(person)),
        "tenureSemester": _label(tenure_semester(person)),
    }
