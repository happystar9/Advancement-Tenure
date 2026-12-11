from datetime import timedelta

from app.lib.fet_forms.letter_response import RESPONSE_DUE_DAYS
from app.lib.fet_forms.step_due_extensions import step_due_extensions
from app.lib.js_values import as_date, parse_js_date
from app.lib.school_zone import SCHOOL_ZONE
from app.lib.review_types import FET_REVIEW_TYPES
from app.lib.semester_sequence import semester_week_friday

SEMESTER_WEEKS = 16
# Older spellings of the combined review types, still accepted here.
DEADLINE_REVIEW_TYPES = FET_REVIEW_TYPES | {"advancement_and_tenure", "advancement_and_interim"}

# Scheduled milestones from docs/notes/at-eligibility-review.md. The note does
# not assign separate deadline weeks to observations or comprehensive review.
STEP_DUE_WEEKS = {
    "dossierDue": 2,
    "letterDue": 8,
    "responseDue": 10,
    "packetDue": SEMESTER_WEEKS,
}


def friday_of_week(semester, week):
    if not semester:
        return None
    start = as_date(semester.get("starts_on"))
    if not start or not 1 <= week <= SEMESTER_WEEKS:
        return None
    return semester_week_friday(start, week).isoformat()


def _dated_semesters(semesters):
    """(start date, semester) pairs, earliest first, skipping any semester without a start date."""
    dated = []

    for item in semesters:
        start = as_date(item.get("starts_on"))

        if start:
            dated.append((start, item))

    return sorted(dated, key=lambda pair: pair[0])


def semester_of(day, semesters):
    """The semester a date falls in. A date in a break belongs to the semester that just ended."""
    if not day:
        return None

    started = [item for start, item in _dated_semesters(semesters) if start <= day]

    return started[-1] if started else None


def following_semester(semester, semesters):
    start = as_date(semester.get("starts_on")) if semester else None

    if not start:
        return None

    return next((item for later, item in _dated_semesters(semesters) if later > start), None)


def letter_shared_at(review):
    review = review or {}

    return review.get("lor_sent_at") or review.get("lorSentAt") or review.get("letterSentAt")


def response_window_end(shared_at):
    """The last day to respond to a letter shared at this time: 14 days on, by the school's calendar."""
    shared = parse_js_date(shared_at)

    if shared is None:
        return None

    return (shared.astimezone(SCHOOL_ZONE).date() + timedelta(days=RESPONSE_DUE_DAYS)).isoformat()


def response_due(scheduled, shared_at):
    """The later of the scheduled date (an admin extension, else week 10) and 14 days after the letter was shared,
    so a letter shared late or shared again after a replacement always gets a full response window."""
    window_end = response_window_end(shared_at)
    dates = [value for value in (scheduled, window_end) if value]

    return max(dates) if dates else None


def review_deadlines(review, semesters):
    """A review's deadlines. Its date_due is the FET packet due date chosen when the FET was made;
    the semester that date falls in sets the other steps by week."""
    review = review or {}
    review_type = str(review.get("review_type") or review.get("type") or review.get("reviewType") or "").strip().lower()
    packet_due = as_date(review.get("date_due") or review.get("dateDue") or "")
    semester = semester_of(packet_due, semesters) if review_type in DEADLINE_REVIEW_TYPES else None
    following = following_semester(semester, semesters)
    extended_dossier_due = as_date(review.get("due_extended_to") or review.get("dueExtendedTo") or "")
    atc_start = as_date(following.get("starts_on")) if following else None
    planned = {
        step: friday_of_week(semester, week)
        for step, week in STEP_DUE_WEEKS.items()
    }
    extensions = step_due_extensions(review)

    return {
        **planned,
        "letterDue": extensions["letterDue"] or planned["letterDue"],
        "packetDue": extensions["packetDue"] or (packet_due.isoformat() if packet_due else None),
        "observationDue": None,
        "comprehensiveDue": None,
        # An admin extension wins over the semester's week-2 date.
        "dossierDue": extended_dossier_due.isoformat() if extended_dossier_due else planned["dossierDue"],
        "responseDue": response_due(
            extensions["responseDue"] or planned["responseDue"], letter_shared_at(review),
        ),
        "atcStartsOn": atc_start.isoformat() if atc_start else None,
    }
