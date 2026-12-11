from datetime import datetime, time

from app.lib.dossiers.aa_review import is_aa_locked
from app.lib.dossiers.dossier_finished import is_review_done
from app.lib.fet_forms.letter_response import response_due_at
from app.lib.js_values import as_date
from app.lib.review_types import FET_REVIEW_TYPES
from app.lib.school_zone import SCHOOL_ZONE
from app.lib.table.overdue import is_overdue, is_row_settled

DOSSIER_DUE_ZONE = SCHOOL_ZONE
DOSSIER_DUE_TIME = time(17, 0)


def dossier_due_cutoff(review, due):
    """FET dossiers are due at 5:00 PM Mountain; other dossiers close at the end of the due day."""
    cutoff = DOSSIER_DUE_TIME if review.get("type") in FET_REVIEW_TYPES else time.max

    return datetime.combine(due, cutoff, tzinfo=DOSSIER_DUE_ZONE)


def due_date_has_passed(review, today=None):
    due = as_date(None if not review else review.get("date_due"))

    if due is None:
        return False

    current = datetime.now(DOSSIER_DUE_ZONE) if today is None else today

    if isinstance(current, datetime):
        if current.tzinfo is None:
            current = current.replace(tzinfo=DOSSIER_DUE_ZONE)

        return current > dossier_due_cutoff(review, due)

    return due < current


def walk_status(review, is_submitted=False, aa_status=None, semesters=(), today=None):
    edit = "done" if is_aa_locked(aa_status) else "action"

    if not is_submitted:
        return {"edit": edit, "respond": "idle", "finalReview": "idle"}

    if not review:
        return {"edit": edit, "respond": "waiting", "finalReview": "idle"}

    return {
        "edit": edit,
        "respond": respond_status(review),
        "finalReview": final_review_status(review, semesters, today),
    }


def respond_status(review):
    if review.get("has_response"):
        return "done"

    if not review.get("has_fet"):
        return "idle"

    if review.get("lor_sent_candidate"):
        return "action"

    return "waiting"


def final_review_status(review, semesters=(), today=None):
    """Done once the review has a final decision by the shared rule, even a denial."""
    if review.get("ended_early_at"):
        return "ended"

    if is_review_done(review, semesters, today):
        return "done"

    has_started = any(
        review.get(column)
        for column in ("fet_forward", "at_changed_at", "provost_forward", "pres_approve", "bot_approve")
    )

    return "waiting" if has_started else "idle"


def _iso_date(value):
    if not value:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()[:10]

    return str(value)[:10]


def walk_dues(review):
    if not review:
        return {"editDue": None, "respondDue": None}

    return {
        "editDue": _iso_date(review.get("date_due")),
        "respondDue": response_due_at(review.get("lor_sent_at")),
    }


def faculty_walk(review, is_submitted=False, today=None, deadlines=None, aa_status=None, semesters=()):
    # The stored date_due is the FET packet due date, so the dossier due date comes from the deadlines.
    if review and deadlines is not None:
        review = {**review, "date_due": deadlines.get("dossierDue")}

    walk = {
        **walk_status(review, is_submitted=is_submitted, aa_status=aa_status, semesters=semesters, today=today),
        **walk_dues(review),
        "isPastDue": due_date_has_passed(review, today),
    }
    if deadlines and deadlines.get("responseDue"):
        walk["respondDue"] = deadlines["responseDue"]

    # The dossier is done once it is shared or locked; a settled review has nothing overdue.
    is_edit_done = is_submitted or walk["edit"] == "done" or is_row_settled(review, semesters, today)
    walk["isEditOverdue"] = is_overdue(walk["editDue"], is_edit_done, today)

    return walk


def letter_status(review):
    review = review or {}

    return {
        "isShared": bool(review.get("lor_sent_candidate")),
        "hasMyResponse": bool(review.get("has_candidate_response")),
        "hasChairResponse": bool(review.get("has_chair_response")),
        "hasDeanResponse": bool(review.get("has_dean_response")),
    }


def fet_assigned_on(review):
    if not review or not review.get("has_fet"):
        return None

    return _iso_date(review.get("date_started"))
