"""The one overdue rule. A due date is overdue from the day after it, by the school's calendar,
while its work is unfinished. Sending the packet finishes the review's packet due date.
Nothing on a review is overdue once the review has a final decision
(approved, turned down, or ended early) or sits in the President's grace period.
"""

from app.lib.table.final_decision import decision_fields, has_final_decision, is_in_president_grace
from app.lib.table.table_format import is_past_due

DEADLINE_KEYS = ("dossierDue", "letterDue", "responseDue", "packetDue")


def is_review_settled(item, semesters=(), today=None):
    """A camelCase review with a final decision, or a default President Recommend still in its grace period."""
    if not item:
        return False

    return has_final_decision(item, semesters, today) or is_in_president_grace(item, semesters, today)


def is_row_settled(row, semesters=(), today=None):
    """is_review_settled for a raw review row (snake_case columns)."""
    return bool(row) and is_review_settled(decision_fields(row), semesters, today)


def is_overdue(due, is_done=False, today=None):
    return not is_done and is_past_due(due, today)


def is_review_overdue(item, semesters=(), today=None):
    """Overdue from the day after the packet due date until the FET sends the packet or the review is settled."""
    if not item or item.get("isFetForward"):
        return False

    due = item.get("dueExtendedTo") or item.get("dateDue")

    return is_overdue(due, is_review_settled(item, semesters, today), today)


def deadline_overdue(deadlines, done_keys=(), is_settled=False, today=None):
    """An overdue flag for each review deadline, keyed like the deadlines. done_keys are steps already finished."""
    deadlines = deadlines or {}

    return {
        key: is_overdue(deadlines.get(key), is_settled or key in done_keys, today)
        for key in DEADLINE_KEYS
    }


def finished_deadlines(*, is_dossier_in=False, is_letter_sent=False, is_fet_forward=False):
    """The deadline keys whose step a review has finished. Forwarding the packet finishes every FET step."""
    finished = []

    if is_dossier_in or is_fet_forward:
        finished.append("dossierDue")

    if is_letter_sent or is_fet_forward:
        finished.append("letterDue")

    if is_fet_forward:
        finished.extend(("responseDue", "packetDue"))

    return tuple(finished)
