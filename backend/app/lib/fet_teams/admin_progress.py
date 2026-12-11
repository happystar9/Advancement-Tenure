"""The administrative steps after the FET packet: recording the A&T recommendation and forwarding
to the Provost, the Provost and President recommendations, and the Board for review types that go there.
When A&T recommends, the Provost and President both start at Recommend; when it does not, each of them
chooses. A Provost recommendation does not fill in the President. Anything they record themselves wins
over the automatic Recommend.
"""

# The FET workflow has six steps, so the administrative steps carry on from 7.
FIRST_ADMIN_STEP = 7

FORWARD_STEP = "forward"
PROVOST_STEP = "provost"
PRESIDENT_STEP = "president"
BOARD_STEP = "board"
RECOMMENDED = "Recommended"
ENDED_STATUS = "Not reached: review ended early"


def _decision_label(is_recommended):
    return RECOMMENDED if is_recommended else "Not recommended"


def _forward_status(team, label):
    if team.get("isAtForward"):
        return f"Sent to Provost: {label}"

    if team.get("isFetForward"):
        return "Waiting for an admin to record the A&T recommendation"

    return "Waiting for the FET packet"


# A&T meets on the packet, then an admin records the committee's recommendation and sends it on in one step.
def _forward_step(team):
    is_sent = bool(team.get("isAtForward"))
    label = _decision_label(team.get("isAtRecommended"))

    return {
        "id": FORWARD_STEP,
        "title": "Record A&T Recommendation and Forward to Provost",
        "reviewer": "A&T",
        "participant": "Admin",
        "isDone": is_sent,
        "isForward": True,
        "canForward": bool(team.get("isFetForward") and team.get("hasLetter") and team.get("hasMemberAgreement")),
        "decision": label if is_sent else "",
        "isNegative": is_sent and not team.get("isAtRecommended"),
        "status": _forward_status(team, label),
    }


def _decision_state(*, reviewer, is_sent, has_decision, is_recommended):
    """Done once the reviewer recorded a position, or holds the automatic Recommend from an A&T Recommend."""
    if has_decision:
        label = _decision_label(is_recommended)

        return {"isDone": True, "isNegative": not is_recommended, "decision": label, "status": label}

    if is_sent and is_recommended:
        return {"isDone": True, "decision": RECOMMENDED, "status": RECOMMENDED}

    return {
        "isDone": False,
        "decision": "",
        "status": f"Awaiting {reviewer} recommendation" if is_sent else "Waiting for recommendation",
    }


def _provost_step(team):
    return {
        "id": PROVOST_STEP,
        "title": "Provost Recommendation",
        "reviewer": "Provost",
        "participant": "Provost",
        "after": FORWARD_STEP,
        **_decision_state(
            reviewer="Provost",
            is_sent=bool(team.get("isAtForward")),
            has_decision=bool(team.get("hasProvostDecision")),
            is_recommended=bool(team.get("isProvostForward")),
        ),
    }


def _president_step(team, provost):
    return {
        "id": PRESIDENT_STEP,
        "title": "President Recommendation",
        "reviewer": "President",
        "participant": "President",
        "after": PROVOST_STEP,
        **_decision_state(
            reviewer="President",
            is_sent=provost["isDone"],
            has_decision=bool(team.get("hasPresidentDecision")),
            is_recommended=bool(team.get("isPresApprove")),
        ),
    }


def _board_status(team, is_reached):
    if team.get("hasBoardDecision"):
        return "Approved" if team.get("isBotApprove") else "Not approved"

    return "Waiting on Board decision" if is_reached else "Waiting for decision"


def _board_step(team, president):
    has_decision = bool(team.get("hasBoardDecision"))

    return {
        "id": BOARD_STEP,
        "title": "Board of Trustees Decision",
        "participant": "Board of Trustees",
        "after": PRESIDENT_STEP,
        "isDone": has_decision,
        "isNegative": has_decision and not team.get("isBotApprove"),
        "status": _board_status(team, president["isDone"]),
    }


def _mark_current(steps, is_ended=False):
    """An admin can end a review early: unfinished steps are then never reached and none is current."""
    done_ids = {step["id"] for step in steps if step["isDone"]}
    marked = []

    for index, step in enumerate(steps):
        is_reached = not step.get("after") or step["after"] in done_ids

        if is_ended and not step["isDone"]:
            marked.append({
                **step,
                "number": FIRST_ADMIN_STEP + index,
                "isReached": False,
                "isCurrent": False,
                "status": ENDED_STATUS,
            })
            continue

        marked.append({
            **step,
            "number": FIRST_ADMIN_STEP + index,
            "isReached": is_reached,
            "isCurrent": is_reached and not step["isDone"],
        })

    return marked


def admin_progress_steps(team):
    provost = _provost_step(team)
    president = _president_step(team, provost)
    board = [_board_step(team, president)] if team.get("goesToBoard") else []

    steps = [_forward_step(team), provost, president, *board]

    return _mark_current(steps, bool(team.get("endedEarlyAt")))
