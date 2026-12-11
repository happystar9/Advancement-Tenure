from app.lib.review_types import goes_to_board
from app.lib.table.fet_step import fet_step_id
from app.lib.table.final_decision import (
    has_board_decision,
    has_final_decision,
    is_awaiting_board,
    is_in_president_grace,
    is_turned_down,
    president_default_ends_on,
)
from app.lib.table.fet_work_steps import (
    DONE,
    FET_STEP_LABELS,
    IN_PROGRESS,
    NOT_STARTED,
    PACKET_SENT_FLAGS,
    fet_work_steps,
    is_packet_sent,
    progress_step,
)
from app.lib.table.table_status import is_ended_early, review_step

# What the Current step column shows once the packet has left the FET; review_step names each stage.
SENT_TO_ATC_LABEL = "Sent to A&T"
STAGE_STEP_IDS = {
    "A&T": "atc",
    "Provost": "provost",
    "President": "president",
    "Board": "board",
}


def _review_type(item):
    return item.get("reviewType") or item.get("type")


def _has_provost_decision(item):
    """The Provost recorded a position, or starts at Recommend because A&T recommended."""
    return bool(item.get("isProvostForward") or item.get("provostChangedAt"))


def _has_reached_provost(item):
    """An admin sent the packet to the Provost and the President together, or one of them already decided."""
    return any(item.get(flag) for flag in PACKET_SENT_FLAGS if flag != "isFetForward")


def _packet_progress(item):
    label = FET_STEP_LABELS["packet"]

    if is_packet_sent(item):
        return progress_step("packet", label, DONE, "Submitted to A&T")

    return progress_step("packet", label, NOT_STARTED, "Not submitted to A&T")


def _atc_progress(item):
    label = FET_STEP_LABELS["forwarded"]

    if _has_reached_provost(item):
        return progress_step("atc", label, DONE, "Sent to the Provost and President")

    if item.get("isFetForward"):
        return progress_step("atc", label, IN_PROGRESS, "Packet is with A&T")

    return progress_step("atc", label, NOT_STARTED, "Waiting for the FET packet")


def _provost_progress(item, semesters, today):
    if _has_provost_decision(item):
        detail = "Recommended" if item.get("isProvostForward") else "Not recommended"

        return progress_step("provost", "Provost", DONE, detail)

    if not _has_reached_provost(item):
        return progress_step("provost", "Provost", NOT_STARTED, "Waiting for A&T")

    if has_final_decision(item, semesters, today):
        return progress_step("provost", "Provost", NOT_STARTED, "No recommendation recorded")

    return progress_step("provost", "Provost", IN_PROGRESS, "Packet is with the Provost")


def _grace_detail(item, semesters):
    ends_on = president_default_ends_on(item, semesters)

    if ends_on is None:
        return "Recommended by default; can change until the semester ends"

    return f"Recommended by default; can change until {ends_on:%b} {ends_on.day}, {ends_on.year}"


def _president_progress(item, semesters, today):
    if is_in_president_grace(item, semesters, today):
        return progress_step("president", "President", IN_PROGRESS, _grace_detail(item, semesters))

    if item.get("presChangedAt") and item.get("isPresApprove") is False:
        return progress_step("president", "President", DONE, "Not approved")

    if item.get("isBotApprove") or item.get("isPresApprove"):
        is_sent_to_board = bool(item.get("isBotApprove")) or goes_to_board(_review_type(item))
        detail = "Sent to the Board" if is_sent_to_board else "Decision recorded"

        return progress_step("president", "President", DONE, detail)

    if _has_reached_provost(item):
        return progress_step("president", "President", IN_PROGRESS, "Packet is with the President")

    return progress_step("president", "President", NOT_STARTED, "Waiting for A&T")


def _board_progress(item):
    if has_board_decision(item):
        detail = "Approved" if item.get("isBotApprove") else "Not approved"

        return progress_step("board", "Board", DONE, detail)

    if is_awaiting_board(item):
        return progress_step("board", "Board", IN_PROGRESS, "Waiting on the Board vote")

    if is_turned_down(item):
        return progress_step("board", "Board", NOT_STARTED, "Not sent: the President did not approve")

    return progress_step("board", "Board", NOT_STARTED, "Waiting for the President")


def _current_step_id(item, semesters, today):
    """Before the packet is sent, the FET's own first unfinished step. After it, the stage review_step names;
    a finished or ended review has no current step."""
    if is_ended_early(item):
        return None

    if not is_packet_sent(item):
        return fet_step_id(item)

    return STAGE_STEP_IDS.get(review_step(item, semesters=semesters, today=today))


def _mark_current(steps, current_id):
    marked = []

    for step in steps:
        is_current = step["id"] == current_id
        current_label = SENT_TO_ATC_LABEL if step["id"] == "atc" else step["label"]

        marked.append({**step, "isCurrent": is_current, "currentLabel": current_label})

    return marked


def fet_progress(item, semesters=(), today=None):
    """Every FET step from dossier review to the President, and the Board for review types that go there.
    The current step is marked; currentLabel is what the Current step column shows for it."""
    board = [_board_progress(item)] if goes_to_board(_review_type(item)) else []
    steps = [
        *fet_work_steps(item),
        _packet_progress(item),
        _atc_progress(item),
        _provost_progress(item, semesters, today),
        _president_progress(item, semesters, today),
        *board,
    ]

    return _mark_current(steps, _current_step_id(item, semesters, today))
