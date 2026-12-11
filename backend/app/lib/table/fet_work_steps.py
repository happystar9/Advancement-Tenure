FET_STEP_LABELS = {
    "dossier": "Review faculty dossier",
    "observation": "Course observations",
    "comprehensive": "Comprehensive review (Form D)",
    "letter": "Letter of Recommendation",
    "responses": "Responses",
    "packet": "Final FET packet",
    "forwarded": "A&T committee",
}

# Any of these means the FET packet has left the FET: A&T, the Provost, the President, or the Board has it.
PACKET_SENT_FLAGS = (
    "isFetForward",
    "isAtForward",
    "isProvostForward",
    "provostChangedAt",
    "isPresApprove",
    "presChangedAt",
    "isBotApprove",
    "botChangedAt",
)

DONE = "Done"
IN_PROGRESS = "In progress"
NOT_STARTED = "Not started"


def progress_step(step_id, label, status, detail):
    return {"id": step_id, "label": label, "status": status, "detail": detail}


def is_packet_sent(item):
    """The FET sent its packet on; its own work steps are behind it from then on."""
    return any(item.get(flag) for flag in PACKET_SENT_FLAGS)


def step_count(value):
    """A count from a row, as a whole number; anything unreadable counts as zero."""
    try:
        return int(float(value or 0))
    except (TypeError, ValueError, OverflowError):
        return 0


def _dossier_progress(item):
    count = step_count(item.get("unreviewedDossierCount"))
    label = FET_STEP_LABELS["dossier"]

    if count > 0:
        noun = "member has" if count == 1 else "members have"

        return progress_step("dossier", label, NOT_STARTED, f"{count} team {noun} not reviewed it")

    return progress_step("dossier", label, DONE, "Reviewed by the team")


def _observation_progress(item):
    count = step_count(item.get("observationCount"))
    label = FET_STEP_LABELS["observation"]

    if count <= 0:
        return progress_step("observation", label, NOT_STARTED, "No observations submitted")

    detail = "1 observation submitted" if count == 1 else f"{count} observations submitted"

    return progress_step("observation", label, DONE, detail)


def _comprehensive_progress(item):
    label = FET_STEP_LABELS["comprehensive"]

    if item.get("hasComprehensiveReview"):
        return progress_step("comprehensive", label, DONE, "On file")

    return progress_step("comprehensive", label, NOT_STARTED, "Not on file")


def _letter_progress(item):
    label = FET_STEP_LABELS["letter"]

    if not item.get("hasFetLetter"):
        return progress_step("letter", label, NOT_STARTED, "Letter is not on file")

    if item.get("allFetMembersAgreed"):
        return progress_step("letter", label, DONE, "Signed by the FET")

    return progress_step("letter", label, IN_PROGRESS, "On file, waiting for FET signatures")


def _response_progress(item):
    if item.get("hasResponse"):
        return progress_step("responses", "Responses", DONE, "At least one response is in")

    if item.get("letterSentAt"):
        return progress_step("responses", "Responses", IN_PROGRESS, "Waiting for chair, dean, or candidate")

    return progress_step("responses", "Responses", NOT_STARTED, "Letter has not been shared yet")


def fet_work_steps(item):
    """The FET's own steps, from dossier review to the responses on its letter."""
    return [
        _dossier_progress(item),
        _observation_progress(item),
        _comprehensive_progress(item),
        _letter_progress(item),
        _response_progress(item),
    ]
