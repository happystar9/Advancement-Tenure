"""Notifications to the candidate's department chair and division dean, and the email that
tells everyone on a review when a response to the FET letter comes in."""

from app.lib.email.email_destinations import (
    CANDIDATE_LETTER,
    FET_PACKET,
    OFFICE_LETTERS,
    candidate_link,
    fet_link,
    office_link,
)
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email
from app.lib.email.review_context import candidate_name

RESPONDER_TITLES = {"candidate": "candidate", "chair": "department chair", "dean": "division dean"}


def chairs_and_deans(context):
    """(person, role title, area) for each chair, then each dean."""
    return [
        *((person, "department chair", "department") for person in context["chairs"]),
        *((person, "division dean", "division") for person in context["deans"]),
    ]


def letter_ready_for_response(context):
    """CD2: the FET shared its letter and the chair and dean can respond."""
    candidate = candidate_name(context)
    due = context["dates"]["responseDue"]

    return [
        make_email(
            "CD2", NOTIFICATION, person,
            f"CD2:review:{context['reviewId']}:{context['review']['lor_revised_at']}",
            f"FET letter ready for your response: {candidate}",
            [
                f"The FET for {candidate} has shared its letter of recommendation, Comprehensive Review, and course "
                f"observations. As {title}, please write a response by {due}.",
            ],
            office_link("Read the letter and respond", title, OFFICE_LETTERS),
            f"The FET letter for {candidate} is ready for your response, due {due}.",
            context["reviewId"],
        )
        for person, title, _area in chairs_and_deans(context)
    ]


def _revised_response_copy(context, responder_kind, responder_name, reader_is_candidate):
    candidate = candidate_name(context)
    title = RESPONDER_TITLES[responder_kind]

    if reader_is_candidate:
        return (
            f"Your {title} updated their response to your FET letter",
            f"{responder_name}, your {title}, submitted a new version of their response to your FET letter.",
        )

    if responder_kind == "candidate":
        return (
            f"The candidate updated their response to the FET letter for {candidate}",
            f"{candidate} submitted a new version of their response to the FET letter.",
        )

    return (
        f"The {title} updated their response to the FET letter for {candidate}",
        f"{responder_name}, {title}, submitted a new version of their response to the FET letter for {candidate}.",
    )


def _response_copy(context, responder_kind, responder_name, reader_is_candidate, is_revision=False):
    if is_revision:
        return _revised_response_copy(context, responder_kind, responder_name, reader_is_candidate)

    candidate = candidate_name(context)
    title = RESPONDER_TITLES[responder_kind]

    if reader_is_candidate:
        return (
            f"Your {title} responded to your FET letter",
            f"{responder_name}, your {title}, submitted a response to your FET letter.",
        )

    if responder_kind == "candidate":
        return (
            f"The candidate responded to the FET letter for {candidate}",
            f"{candidate} submitted their response to the FET letter.",
        )

    return (
        f"The {title} responded to the FET letter for {candidate}",
        f"{responder_name}, {title}, submitted a response to the FET letter for {candidate}.",
    )


def response_submitted(context, responder_kind, responder_id, responder_name, responses_done, revision_id=None):
    """CD4: tells the candidate, chair, dean and every FET member, except whoever responded.
    revision_id is the id of a new version replacing a submitted response, so each version is announced once."""
    review_id = context["reviewId"]
    key = f"CD4:review:{review_id}:{responder_kind}:{context['review']['lor_revised_at']}"
    key = f"{key}:version:{revision_id}" if revision_id else key
    readers = [
        (context["candidate"], True, candidate_link("Read it", CANDIDATE_LETTER)),
        *((person, False, office_link("Read it", title, OFFICE_LETTERS)) for person, title, _area in chairs_and_deans(context)),
        *((member, False, fet_link("Read it", member, review_id, FET_PACKET)) for member in context["fet"]),
    ]
    emails = []

    for person, is_candidate, action in readers:
        if person["id"] == responder_id:
            continue

        subject, opener = _response_copy(context, responder_kind, responder_name, is_candidate, bool(revision_id))
        emails.append(make_email(
            "CD4", NOTIFICATION, person,
            key,
            subject,
            [f"{opener} Responses received so far: {min(responses_done, 3)} of 3."],
            action,
            opener,
            context["reviewId"],
        ))

    return emails
