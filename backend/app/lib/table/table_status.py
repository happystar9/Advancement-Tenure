from app.lib.people.tenure_status import is_tenure_track, is_tenured
from app.lib.review_types import FET_REVIEW_TYPES, goes_to_board
from app.lib.table.fet_step import fet_step_id
from app.lib.table.fet_work_steps import FET_STEP_LABELS
from app.lib.table.final_decision import is_in_president_grace, is_turned_down
from app.lib.table.overdue import is_review_overdue


ENDED_EARLY_LABEL = "Ended early by admin"
ENDED_EARLY_STEP = "Ended early"
# The President or Board said Don't Recommend; same wording as past reviews on the dossier page.
NOT_APPROVED_LABEL = "Not approved"


def is_ended_early(item):
    return bool((item or {}).get("endedEarlyAt"))


def _review_type(item):
    return (item or {}).get("type") or (item or {}).get("reviewType")


def _is_with_president(item):
    """The Provost recommended or recorded Don't Recommend; either way the President still has to choose."""
    return bool(item.get("isProvostForward") or item.get("provostChangedAt"))


def _is_at_at(item):
    """The FET sent the packet to A&T and an admin has not sent it on yet."""
    return bool(item.get("isFetForward")) and not item.get("isAtForward")


def review_status(item, semesters=(), today=None):
    if is_ended_early(item):
        return ENDED_EARLY_LABEL

    if item.get("isBotApprove"):
        return "Approved"

    if is_turned_down(item):
        return NOT_APPROVED_LABEL

    if is_review_overdue(item, semesters, today):
        return "Overdue"

    # The President's automatic Recommend is still open to change, so it reads like an undecided President.
    if is_in_president_grace(item, semesters, today):
        return "Forwarded"

    if item.get("isPresApprove"):
        if goes_to_board(_review_type(item)):
            return "President approved"

        return "Approved"

    if _is_with_president(item):
        return "Forwarded"

    if item.get("isAtForward"):
        return "At Provost"

    if _is_at_at(item):
        return "At A&T"

    return "In review"


def _fet_work_step(item):
    return FET_STEP_LABELS[fet_step_id(item)]


def review_step(item, has_fet=False, semesters=(), today=None):
    if is_ended_early(item):
        return ENDED_EARLY_STEP

    if item.get("isBotApprove"):
        return "Complete"

    if is_turned_down(item):
        return NOT_APPROVED_LABEL

    # A Board-bound packet goes to the Board once the President recommends it.
    if goes_to_board(_review_type(item)) and item.get("isPresApprove"):
        return "Board"

    if is_in_president_grace(item, semesters, today):
        return "President"

    if item.get("isPresApprove"):
        return "Complete"

    if _is_with_president(item):
        return "President"

    if item.get("isAtForward"):
        return "Provost"

    if has_fet:
        return _fet_work_step(item)

    return "A&T"


FET_OUTCOME_LABELS = {
    "Complete": "Approved",
    NOT_APPROVED_LABEL: NOT_APPROVED_LABEL,
    "Board": "With Board",
    "President": "With President",
    "Provost": "With Provost",
    "A&T": "With A&T",
    ENDED_EARLY_STEP: ENDED_EARLY_LABEL,
}


def fet_outcome(item, semesters=(), today=None):
    return FET_OUTCOME_LABELS[review_step(item, semesters=semesters, today=today)]


def in_review_label(item, is_complete):
    if is_ended_early(item):
        return ENDED_EARLY_STEP

    return "Complete" if is_complete else "In review"


def letter_response_status(item):
    if not item.get("letterSentAt"):
        return "Awaiting FET letter"

    if item.get("hasResponse"):
        return "Response in"

    return "Not started"


ADJUNCT_EMPLOYEE_CLASSES = {"adjunct employees"}


def is_adjunct(employee_class):
    """Banner employee classes the All faculty table hides."""
    return str(employee_class or "").strip().lower() in ADJUNCT_EMPLOYEE_CLASSES


def without_adjuncts(faculty):
    return [person for person in faculty if not is_adjunct(person.get("employeeClass"))]


# Banner employee classes that are not teaching faculty; the admin All faculty table hides them.
# Every coaching class counts, part-time coaching included. Banner spells one class
# "Full-Tiime Non-Exempt"; the corrected spelling is kept in case Banner fixes it.
NON_FACULTY_EMPLOYEE_CLASSES = {
    "permanent part time hourly",
    "full tiime non exempt",
    "full time non exempt",
    "short term part time",
}


def is_non_faculty(employee_class):
    text = " ".join(str(employee_class or "").lower().replace("-", " ").split())

    return text in NON_FACULTY_EMPLOYEE_CLASSES or "coach" in text


def without_non_faculty(faculty):
    return [person for person in faculty if not is_non_faculty(person.get("employeeClass"))]


def faculty_track(tenure_status, employee_class=None):
    """Adjuncts and others off the tenure line show their Banner employee class."""
    if is_tenured(tenure_status):
        return "Tenured"

    if is_tenure_track(tenure_status):
        return "Tenure-track"

    return employee_class or "Not tenure-track"


def faculty_track_group(tenure_status):
    """Tenured faculty count as tenure track; everyone else is non-tenure track."""
    if is_tenured(tenure_status) or is_tenure_track(tenure_status):
        return "tenure-track"

    return "non-tenure-track"


def _is_fet_review_type(review_type):
    return review_type in FET_REVIEW_TYPES


def has_fet_team(review):
    return bool(review and (review.get("fetLeadName") or review.get("fetTeamNames")))


def needs_fet_team(review):
    return bool(review and _is_fet_review_type(_review_type(review)) and not has_fet_team(review))


def faculty_status(review, semesters=(), today=None):
    if not review:
        return "Building dossier"

    if is_ended_early(review):
        return ENDED_EARLY_LABEL

    if review.get("isBotApprove"):
        return "Complete"

    if is_turned_down(review):
        return NOT_APPROVED_LABEL

    if is_in_president_grace(review, semesters, today):
        return "With President"

    if review.get("isPresApprove"):
        if goes_to_board(_review_type(review)):
            return "With Board"

        return "Complete"

    if _is_with_president(review):
        return "With President"

    if review.get("isAtForward"):
        return "With Provost"

    if _is_at_at(review):
        return "In A&T"

    if has_fet_team(review):
        return "In FET"

    if needs_fet_team(review):
        return "Not started"

    return "Building dossier"


def faculty_queue(review, semesters=(), today=None):
    if not review:
        return "—"

    if is_ended_early(review):
        return ENDED_EARLY_LABEL

    if needs_fet_team(review):
        return "Needs evaluation team"

    if has_fet_team(review):
        return "Evaluation team in progress"

    return review_status(review, semesters, today)


def faculty_next_step(review, semesters=(), today=None):
    if not review:
        return "No review activity this cycle."

    if is_ended_early(review):
        return ENDED_EARLY_LABEL

    if needs_fet_team(review):
        return "Create Faculty Evaluation Team"

    if has_fet_team(review) and not review.get("isFetForward") and not review.get("isAtForward"):
        return "Faculty Evaluation Team in progress"

    return review_step(review, semesters=semesters, today=today)


def at_status(review, semesters=(), today=None):
    if not review or not (review.get("isFetForward") or review.get("isAtForward")):
        return "—"

    if is_ended_early(review):
        return ENDED_EARLY_LABEL

    if review.get("isBotApprove"):
        return "Complete"

    if is_turned_down(review):
        return NOT_APPROVED_LABEL

    if is_in_president_grace(review, semesters, today):
        return "President"

    if review.get("isPresApprove"):
        if goes_to_board(_review_type(review)):
            return "Board"

        return "Complete"

    if _is_with_president(review):
        return "President"

    if review.get("isAtForward"):
        return "Provost"

    return "In A&T"


PAST_FET_FLAGS = (
    "isFetForward",
    "isAtForward",
    "isProvostForward",
    "isPresApprove",
    "isBotApprove",
    "endedEarlyAt",
)


def admin_stage(item):
    if any(item.get(flag) for flag in PAST_FET_FLAGS):
        return ""

    if needs_fet_team(item):
        return "needs-fet"

    if item.get("aaStatus") == "pending":
        return "submitted"

    if not item.get("dossierSubmittedAt"):
        return "preparing"

    return ""


def needs_aa_approval(item):
    """Waiting on Academic Affairs, or approved but still waiting for a FET to share it with."""
    if any(item.get(flag) for flag in PAST_FET_FLAGS):
        return False

    status = item.get("aaStatus")

    return status == "pending" or (status == "approved" and not has_fet_team(item))


def needs_mou(item):
    return not item.get("hasMou") and admin_stage(item) != ""


def needs_annual_evaluation(item):
    return not item.get("hasAnnualEvaluation") and admin_stage(item) != ""


# A&T has the packet once the FET sends it; an admin records the committee's recommendation when sending it on.
def needs_forwarding(item):
    return bool(item.get("isFetForward")) and not item.get("isAtForward") and not is_ended_early(item)
