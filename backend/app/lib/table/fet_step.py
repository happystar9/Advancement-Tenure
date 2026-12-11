from app.lib.fet_forms.step_due_extensions import step_due_extensions
from app.lib.table.final_decision import is_awaiting_board
from app.lib.table.overdue import deadline_overdue, finished_deadlines, is_overdue, is_review_settled
from app.lib.table.fet_work_steps import DONE, FET_STEP_LABELS, fet_work_steps, is_packet_sent

# Dossier review, observations, and Form D have no calendar week of their own, so they fall
# behind once the week-8 letter deadline passes.
STEP_DEADLINE_KEYS = {
    "dossier": "letterDue",
    "observation": "letterDue",
    "comprehensive": "letterDue",
    "letter": "letterDue",
    "responses": "responseDue",
    "packet": "packetDue",
}

# Deadlines the detail view shows on each step's panel.
PANEL_DEADLINE_KEYS = ("letterDue", "responseDue", "packetDue")

BEHIND = "Behind"
ON_TRACK = "On track"

# The admin review progress page groups reviews into six stages, from dossier to the Board.
DOSSIER_GROUP = "dossier"
OBSERVATIONS_GROUP = "observations"
LETTER_GROUP = "letter"
NEEDS_FORWARDING_GROUP = "needs-forwarding"
AWAITING_DECISIONS_GROUP = "awaiting-decisions"
AWAITING_BOARD_GROUP = "awaiting-board"
OBSERVATION_STEPS = ("dossier", "observation", "comprehensive")


def fet_step_id(item):
    """The FET's current step: its first unfinished work step, then the packet, then "forwarded" once sent to A&T."""
    if is_packet_sent(item):
        return "forwarded"

    unfinished = next((step for step in fet_work_steps(item) if step["status"] != DONE), None)

    return unfinished["id"] if unfinished else "packet"


def _forwarded_group_id(item):
    if is_awaiting_board(item):
        return AWAITING_BOARD_GROUP

    if item.get("isAtForward"):
        return AWAITING_DECISIONS_GROUP

    return NEEDS_FORWARDING_GROUP


def fet_group_id(item):
    step = fet_step_id(item)

    if step == "forwarded":
        return _forwarded_group_id(item)

    if item.get("aaStatus") != "approved":
        return DOSSIER_GROUP

    if step in OBSERVATION_STEPS:
        return OBSERVATIONS_GROUP

    return LETTER_GROUP


def _panel_overdue(item, deadlines, is_settled, today):
    finished = finished_deadlines(
        is_letter_sent=bool(item.get("letterSentAt")),
        is_fet_forward=bool(item.get("isFetForward")),
    )
    overdue = deadline_overdue(deadlines, finished, is_settled, today)

    return {key: overdue[key] for key in PANEL_DEADLINE_KEYS}


def fet_step_fields(item, deadlines=None, today=None, semesters=()):
    """The FET's current step and its due dates. The current step is unfinished by definition;
    the packet is finished once the FET forwards it. A settled review has nothing overdue."""
    step = fet_step_id(item)
    deadlines = deadlines or {}
    due = deadlines.get(STEP_DEADLINE_KEYS.get(step, ""))
    is_settled = is_review_settled(item, semesters, today)
    is_behind = is_overdue(due, is_settled, today)

    return {
        "fetStep": step,
        "fetStepLabel": FET_STEP_LABELS[step],
        "fetStepDue": due or "—",
        "fetPacketDue": deadlines.get("packetDue") or "—",
        "isFetStepOverdue": is_behind,
        "isFetPacketOverdue": is_overdue(deadlines.get("packetDue"), is_settled or bool(item.get("isFetForward")), today),
        "fetGroup": fet_group_id(item),
        "isBehind": is_behind,
        "pace": BEHIND if is_behind else ON_TRACK,
        "fetDeadlines": {key: deadlines.get(key) for key in PANEL_DEADLINE_KEYS},
        "fetDeadlineOverdue": _panel_overdue(item, deadlines, is_settled, today),
        "fetDueExtensions": step_due_extensions(item),
    }
