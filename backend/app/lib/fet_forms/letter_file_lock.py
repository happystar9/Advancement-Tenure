from app.errors import HttpError
from app.lib.fet_forms.letter_response import author_role_for_faculty
from app.lib.fet_forms.packet_lock import raise_if_packet_closed
from app.repositories.fet_forms.review_packet_repository import find_packet_lock_reason
from app.repositories.fet_forms.letter_response_repository import (
    find_submitted_response_authors,
)

FEEDBACK_ROLES = {"candidate", "chair", "dean"}
LETTER_SENT = "sent"
AWAITING_FEEDBACK = "feedback"

ACTIONS = {
    "letter": "change the letter of recommendation",
    "dissent": "change a letter of dissent",
    "agreement": "agree or disagree",
    "comprehensive": "change the comprehensive review",
    "additional": "change an additional comprehensive review",
}

FEEDBACK_MESSAGES = {
    "letter": (
        "Cannot change the letter of recommendation while it is out "
        "for candidate, chair, and dean feedback"
    ),
    "dissent": (
        "Cannot change a letter of dissent while the letter is out "
        "for candidate, chair, and dean feedback"
    ),
}


def required_feedback_roles(review):
    if not review:
        return set()

    needed = set()

    if review.get("lorSentCandidate") and review.get("candidateId"):
        needed.add("candidate")

    if review.get("lorSentChair") and review.get("chairId"):
        needed.add("chair")

    if review.get("lorSentDean") and review.get("deanId"):
        needed.add("dean")

    return needed


def submitted_feedback_roles(review, response_rows):
    roles = set()

    for row in response_rows or []:
        role = author_role_for_faculty(row.get("created_by_faculty_id"), review)

        if role in FEEDBACK_ROLES:
            roles.add(role)

    return roles


def all_feedback_received(review, response_rows):
    needed = required_feedback_roles(review)

    if not needed:
        return False

    return needed <= submitted_feedback_roles(review, response_rows)


async def letter_file_lock_reason(review):
    if not review:
        return None

    packet_reason = await find_packet_lock_reason(review.get("id"))

    if packet_reason:
        return packet_reason

    if not review.get("lorSentAt"):
        return None

    authors = await find_submitted_response_authors(review.get("id"))

    if all_feedback_received(review, authors):
        return None

    return AWAITING_FEEDBACK


async def require_letter_files_unlocked(review, kind):
    reason = await letter_file_lock_reason(review)

    if reason == AWAITING_FEEDBACK:
        raise HttpError(409, FEEDBACK_MESSAGES[kind])

    raise_if_packet_closed(reason, ACTIONS[kind])


async def letter_stance_lock_reason(review):
    if not review:
        return None

    packet_reason = await find_packet_lock_reason(review.get("id"))

    if packet_reason:
        return packet_reason

    if review.get("lorSentAt"):
        return LETTER_SENT

    return None


# Team stances (agreeing, dissents, Form D and its additional reviews) close once the letter is sent.
async def require_letter_stance_unlocked(review, kind):
    reason = await letter_stance_lock_reason(review)

    if reason == LETTER_SENT:
        raise HttpError(409, f"Cannot {ACTIONS[kind]} after the letter of recommendation is sent")

    raise_if_packet_closed(reason, ACTIONS[kind])
