from app.lib.js_values import to_iso_date

# Which review flag says the FET letter was shared with each responding role.
SHARED_FLAGS = {
    "department_chair": "isLetterSentChair",
    "division_dean": "isLetterSentDean",
}

# The responder each acting role answers as.
VIEWER_PARTY = {
    "department_chair": "chair",
    "division_dean": "dean",
}

PARTY_LABELS = {
    "candidate": "Candidate",
    "chair": "Chair",
    "dean": "Dean",
}

ALL_RESPONSES_IN = "All responses in"
RESPONSES_CLOSED = "Responses closed"


def is_letter_shared_with(item, role_name):
    if not item.get("letterSentAt"):
        return False

    flag = SHARED_FLAGS.get(role_name)

    return bool(item.get(flag)) if flag else True


def own_response_status(own_response):
    if not own_response:
        return "not-started"

    return "submitted" if own_response.get("is_submitted") else "draft"


def waiting_on(progress, viewer_party, is_own_submitted):
    waiting = ["you"] if viewer_party and not is_own_submitted else []

    for party, label in PARTY_LABELS.items():
        state = (progress or {}).get(party) or {}

        if party != viewer_party and state.get("isSent") and not state.get("isSubmitted"):
            waiting.append(label)

    return waiting


def join_names(names):
    if len(names) <= 2:
        return " and ".join(names)

    return ", ".join(names[:-1]) + ", and " + names[-1]


def response_status_label(waiting):
    if not waiting:
        return ALL_RESPONSES_IN

    return "Waiting on " + join_names(waiting)


def are_responses_closed(item):
    """Responses close once the FET sends the packet to A&T or an admin ends the review early."""
    return bool(item.get("isFetForward") or item.get("endedEarlyAt"))


def queue_status_label(is_shared, is_closed, waiting):
    if not is_shared:
        return "Awaiting FET letter"

    if is_closed:
        return RESPONSES_CLOSED

    return response_status_label(waiting)


def letter_queue_fields(item, role_name, own_response, progress):
    is_shared = is_letter_shared_with(item, role_name)
    is_closed = are_responses_closed(item)
    status = own_response_status(own_response)
    is_own_submitted = status == "submitted"
    waiting = waiting_on(progress, VIEWER_PARTY.get(role_name), is_own_submitted)

    return {
        "isLetterShared": is_shared,
        "letterReceived": to_iso_date(item.get("letterSentAt")) if is_shared else None,
        "ownResponseStatus": status,
        "ownResponseSavedAt": to_iso_date(own_response.get("updated_at")) if own_response else None,
        "status": queue_status_label(is_shared, is_closed, waiting),
        "isAllResponsesIn": is_shared and not waiting,
        "isResponsesClosed": is_closed,
        "isNeedsAction": is_shared and not is_own_submitted and not is_closed,
        "isFinished": is_shared and (is_own_submitted or is_closed),
    }
