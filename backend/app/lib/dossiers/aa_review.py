from datetime import date, timedelta

from app.errors import HttpError
from app.lib.auth.acting import acting_from_request

AA_EXEMPT_REVIEW_TYPES = frozenset(("annual",))
AA_LOCKED_STATUSES = frozenset(("pending", "approved"))
RETURN_NOTE_LIMIT = 4000
AUTO_EXTENSION_DAYS = 7

DECISION_FROM = {
    "approve": "pending",
    "return": "pending",
    "undo": "approved",
}

DECISION_TO = {
    "approve": "approved",
    "return": "returned",
    "undo": "pending",
}

DECISION_ERRORS = {
    "approve": "Only a dossier waiting for Academic Affairs can be approved",
    "return": "Only a dossier waiting for Academic Affairs can be returned to faculty",
    "undo": "Only an approved dossier can be pulled back from the FET",
}


def needs_aa_review(review_type):
    if not review_type:
        return False

    return str(review_type).strip().lower() not in AA_EXEMPT_REVIEW_TYPES


def is_aa_cleared(review_type, aa_status):
    """Same rule as aa_cleared_sql: approved, or a review type that skips Academic Affairs."""
    if not needs_aa_review(review_type):
        return True

    return aa_status == "approved"


def submitted_aa_status(review_type):
    return "pending" if needs_aa_review(review_type) else None


def aa_decision_error(aa_status, decision):
    if decision not in DECISION_FROM:
        return "Unknown Academic Affairs decision"

    if aa_status != DECISION_FROM[decision]:
        return DECISION_ERRORS[decision]

    return None


def is_aa_locked(aa_status):
    return aa_status in AA_LOCKED_STATUSES


def parse_return_note(value):
    note = value.strip() if isinstance(value, str) else ""

    if not note:
        return None, "Add a note telling the faculty member what is missing"

    if len(note) > RETURN_NOTE_LIMIT:
        return None, f"Keep the note under {RETURN_NOTE_LIMIT} characters"

    return note, None


def parse_extension(value, today=None):
    if value is None or value == "":
        return None, None

    try:
        extended = date.fromisoformat(str(value)[:10])
    except ValueError:
        return None, "Choose a valid due date"

    if extended < (today or date.today()):
        return None, "The new due date cannot be in the past"

    return extended, None


def returned_due_date(current_due, manual_extension, today=None):
    if manual_extension:
        return manual_extension

    if not current_due:
        return None

    due = current_due if isinstance(current_due, date) else date.fromisoformat(str(current_due)[:10])
    minimum = (today or date.today()) + timedelta(days=AUTO_EXTENSION_DAYS)

    return minimum if due < minimum else None


def aa_cleared_sql(review_alias, dossier_alias):
    exempt = ", ".join(f"'{review_type}'" for review_type in sorted(AA_EXEMPT_REVIEW_TYPES))

    return f"""(
        {dossier_alias}.aa_status = 'approved'
        OR (SELECT type FROM review_type WHERE id = {review_alias}.type_id) IN ({exempt})
    )"""


def require_aa_admin(req):
    if acting_from_request(req)["role_name"] != "admin":
        raise HttpError(403, "Only Academic Affairs can review dossiers")
