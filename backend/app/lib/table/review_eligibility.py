from datetime import date, datetime, timezone

from app.lib.people.ranks import NEXT_RANK, clean_rank
from app.lib.people.review_clock import INTERIM_SEMESTER, TENURE_SEMESTER, review_semester_starts_on
from app.lib.people.review_schedule import advancement_semester
from app.lib.people.tenure_status import is_tenure_track
from app.lib.semester_sequence import semester_dates


def _today(today=None):
    """Today's date in UTC; accepts a date, a naive datetime (taken as UTC), or nothing."""
    if isinstance(today, date) and not isinstance(today, datetime):
        return today

    current = today or datetime.now(timezone.utc)

    if current.tzinfo is None:
        return current.replace(tzinfo=timezone.utc).date()

    return current.astimezone(timezone.utc).date()


def advancement_starts_on(person, semesters=None):
    """First day of the rank's advancement semester, or None at the top rank or without dates."""
    if clean_rank(person.get("rank")) not in NEXT_RANK:
        return None

    semester = advancement_semester(person)

    if semester is None:
        return None

    year, term = semester

    return semester_dates(semesters, year, term)[0]


def needs_advancement_review(person, today=None, semesters=None):
    """Advancement is open from the start of the rank's advancement semester; applying still needs an opt-in."""
    starts_on = advancement_starts_on(person, semesters)

    return starts_on is not None and _today(today) >= starts_on


def needs_tenure_review(tenure_status, employment_start, today=None, semesters=None, tenure_reduction=None):
    """Tenure-track faculty need tenure from the start of their tenth clock semester."""
    if not is_tenure_track(tenure_status):
        return False

    starts_on = review_semester_starts_on(employment_start, TENURE_SEMESTER, tenure_reduction, semesters)

    return starts_on is not None and _today(today) >= starts_on


def needs_interim_review(
    tenure_status,
    employment_start,
    has_interim_review=False,
    today=None,
    semesters=None,
    tenure_reduction=None,
):
    """Tenure-track faculty need Interim from their fourth clock semester until Tenure is due."""
    if has_interim_review or not is_tenure_track(tenure_status):
        return False

    interim_on = review_semester_starts_on(employment_start, INTERIM_SEMESTER, tenure_reduction, semesters)
    tenure_on = review_semester_starts_on(employment_start, TENURE_SEMESTER, tenure_reduction, semesters)

    if interim_on is None or tenure_on is None:
        return False

    return interim_on <= _today(today) < tenure_on


def review_eligibility(person, today=None, semesters=None):
    return {
        "needsAdvancement": needs_advancement_review(person, today=today, semesters=semesters),
        "needsTenure": needs_tenure_review(
            person.get("tenureStatus"),
            person.get("employmentStart"),
            today=today,
            semesters=semesters,
            tenure_reduction=person.get("tenureReduction"),
        ),
        "needsInterim": needs_interim_review(
            person.get("tenureStatus"),
            person.get("employmentStart"),
            has_interim_review=person.get("hasInterimReview"),
            today=today,
            semesters=semesters,
            tenure_reduction=person.get("tenureReduction"),
        ),
    }
