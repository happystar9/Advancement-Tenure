"""The tenure clock values the faculty record sheet shows, worked out here so the sheet never
counts semesters itself. While an admin edits, the sheet sends its draft and gets back the
linked eligibility year, reduction and review semesters.
"""

from app.lib.people.record_fields import ELIGIBLE_KEY, MAX_REDUCTION, REDUCTION_KEY, YEAR, eligible_year
from app.lib.people.review_clock import INTERIM_SEMESTER, TENURE_SEMESTER, reduced_semester, review_semester_term
from app.lib.people.tenure_status import is_tenure_track, is_tenured
from app.lib.semester_sequence import term_calendar_year, term_label

NOT_NEEDED = "Not needed"
CLOCK_KEYS = ("hired", "track", REDUCTION_KEY, ELIGIBLE_KEY)


def is_on_tenure_clock(status):
    return is_tenure_track(status) or is_tenured(status)


def _semester_label(hired, number):
    term = review_semester_term(hired, number)

    if term is None:
        return ""

    academic_year, name = term

    return term_label(term_calendar_year(academic_year, name), name)


def review_terms(hired, status, reduction):
    """{"interimReview", "tenureReview"} semester labels; Interim is skipped when a reduction leaves no room."""
    if not hired or not is_on_tenure_clock(status):
        return {"interimReview": "", "tenureReview": ""}

    interim = reduced_semester(INTERIM_SEMESTER, reduction)
    tenure = reduced_semester(TENURE_SEMESTER, reduction)

    return {
        "interimReview": _semester_label(hired, interim) if interim < tenure else NOT_NEEDED,
        "tenureReview": _semester_label(hired, tenure),
    }


def link_tenure_clock(fields, changed_key, base_year):
    """Eligibility and reduction for the draft: whichever one was edited last decides the other."""
    eligible = fields.get(ELIGIBLE_KEY) or ""
    reduction = fields.get(REDUCTION_KEY) or ""

    if base_year is None:
        return eligible, reduction

    if changed_key != ELIGIBLE_KEY:
        return eligible_year(base_year, reduction), reduction

    text = eligible.strip()

    if not text:
        return eligible, ""

    if not YEAR.match(text):
        return eligible, reduction

    years = base_year - int(text)

    return eligible, str(years) if 0 < years <= MAX_REDUCTION else ""


def tenure_clock_preview(fields, changed_key, base_year):
    eligible, reduction = link_tenure_clock(fields, changed_key, base_year)

    return {
        ELIGIBLE_KEY: eligible,
        REDUCTION_KEY: reduction,
        **review_terms(fields.get("hired"), fields.get("track"), reduction),
    }
