"""Notifications to FET members and the FET lead. Each takes a review context from
load_review_context and returns a list of emails to queue."""

from app.lib.audit.request_actor import to_person_name
from app.lib.email.email_destinations import (
    FET_COMPREHENSIVE,
    FET_DOSSIER,
    FET_LETTER,
    FET_OVERVIEW,
    FET_PACKET,
    fet_link,
)
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email, person_with_department
from app.lib.email.review_context import candidate_name, fet_lead, format_date

LETTER_DOCUMENT = "letter"
COMPREHENSIVE_DOCUMENT = "comprehensive"


def added_to_team(context):
    """F1: one email per member, worded for the lead or a member. A role change sends again."""
    dates = context["dates"]
    candidate = candidate_name(context)
    lead = fet_lead(context)
    emails = []

    for member in context["fet"]:
        role = "lead" if member["isLead"] else "member"
        role_line = "You are the FET lead." if member["isLead"] else (
            f"Your FET lead is {to_person_name(lead)}." if lead else ""
        )
        subject = (
            f"You are leading the FET for {candidate}" if member["isLead"] else f"You are on the FET for {candidate}"
        )
        emails.append(make_email(
            "F1", NOTIFICATION, member, f"F1:review:{context['reviewId']}:{role}", subject,
            [
                "You have been added to the Faculty Evaluation Team (FET) for "
                f"{person_with_department(context['candidate'])}, {context['reviewType']} review. {role_line}".strip(),
                "Key dates:\n"
                f"- Dossier due from the candidate: {dates['dossierDue']}\n"
                f"- Letter, Comprehensive Review, and observations shared: {dates['letterDue']}\n"
                f"- Final packet: {dates['packetDue']}",
                "You can open the dossier once Academic Affairs approves it. You will get an email when it is ready.",
                "FET work is confidential. Please do not discuss it outside the team.",
            ],
            fet_link("Open the team page", member, context["reviewId"], FET_OVERVIEW),
            subject + ".",
            context["reviewId"],
        ))

    return emails


def dossier_ready(context, submitted_at):
    """F2: the dossier was approved and the FET can open it."""
    candidate = candidate_name(context)
    lead = fet_lead(context)
    emails = []

    for member in context["fet"]:
        next_step = (
            "As lead, please schedule the team planning meeting and the meeting with the candidate."
            if member["isLead"] else
            (f"Your lead, {to_person_name(lead)}, will set up a planning meeting." if lead else "")
        )
        access_end = member.get("accessEndsAt")
        emails.append(make_email(
            "F2", NOTIFICATION, member, f"F2:review:{context['reviewId']}:{submitted_at}",
            f"The dossier for {candidate} is ready",
            [
                f"The dossier for {candidate} was approved and is ready for your FET. {next_step}".strip(),
                "Your access lasts until the packet goes to the Provost"
                + (f", or until {format_date(access_end)}." if access_end else "."),
            ],
            fet_link("Open the dossier", member, context["reviewId"], FET_DOSSIER),
            f"The dossier for {candidate} is ready for your FET.",
            context["reviewId"],
        ))

    return emails


def letter_uploaded(context, uploader_id, is_revised, version_key):
    """F4: the lead uploaded the letter, or a revised one. Goes to everyone but the uploader."""
    candidate = candidate_name(context)

    if is_revised:
        subject = f"The FET letter for {candidate} was revised"
        opener = (
            f"Your FET lead uploaded a revised letter for {candidate}. Earlier agreements were cleared, "
            "so please review it and mark again whether you agree."
        )
    else:
        subject = f"Please review the FET letter for {candidate}"
        opener = f"Your FET lead uploaded the letter of recommendation for {candidate}."

    return [
        make_email(
            "F4", NOTIFICATION, member, f"F4:review:{context['reviewId']}:{version_key}", subject,
            [
                opener,
                "Read it and mark that you agree, or upload your own letter if you disagree.",
                f"The letter is due to the candidate, chair, and dean by {context['dates']['letterDue']}.",
            ],
            fet_link("Open the letter", member, context["reviewId"], FET_LETTER),
            subject + ".",
            context["reviewId"],
        )
        for member in context["fet"]
        if member["id"] != uploader_id
    ]


def comprehensive_ready(context, submitter_id, version_key):
    """F5: the group Comprehensive Review is ready for every member to acknowledge."""
    candidate = candidate_name(context)
    subject = f"Please acknowledge the Comprehensive Review for {candidate}"

    return [
        make_email(
            "F5", NOTIFICATION, member, f"F5:review:{context['reviewId']}:{version_key}", subject,
            [
                f"Your FET lead uploaded the Comprehensive Review for {candidate}. Please read it and acknowledge it. "
                "If you disagree, you can file your own Comprehensive Review.",
            ],
            fet_link("Open the Comprehensive Review", member, context["reviewId"], FET_COMPREHENSIVE),
            subject + ".",
            context["reviewId"],
        )
        for member in context["fet"]
        if member["id"] != submitter_id
    ]


def team_ready(context):
    """L2: every member marked the letter and acknowledged the Comprehensive Review."""
    lead = fet_lead(context)
    members = context["fet"]
    is_ready = bool(members) and all(m["letterMark"] is not None and m["formDMark"] is not None for m in members)

    if not lead or not is_ready:
        return []

    candidate = candidate_name(context)
    did_all_agree = all(member["letterMark"] is True for member in members)
    marked = "agreed to the letter" if did_all_agree else "marked the letter"
    subject = f"Your FET is ready to share the letter for {candidate}"

    return [make_email(
        "L2", NOTIFICATION, lead, f"L2:review:{context['reviewId']}:{context['review']['lor_revised_at']}", subject,
        [
            f"Every member has {marked} and acknowledged the Comprehensive Review. You can now share the letter, "
            f"Comprehensive Review, and observations with {candidate}, the department chair, and the division dean.",
        ],
        fet_link("Share it", lead, context["reviewId"], FET_LETTER),
        subject + ".",
        context["reviewId"],
    )]


def member_disagreed(context, member_id, document):
    """L3: a member disagreed with the letter or the Comprehensive Review."""
    lead = fet_lead(context)
    member = next((item for item in context["fet"] if item["id"] == member_id), None)

    if not lead or not member or lead["id"] == member_id:
        return []

    candidate = candidate_name(context)
    name = to_person_name(member)
    detail = (
        "They can upload their own letter, which goes in the packet with the team letter."
        if document == LETTER_DOCUMENT else
        "They can file their own Comprehensive Review."
    )
    document_name = "letter of recommendation" if document == LETTER_DOCUMENT else "Comprehensive Review"

    return [make_email(
        "L3", NOTIFICATION, lead, f"L3:review:{context['reviewId']}:{member_id}:{document}",
        "A member of your FET disagreed",
        [f"{name} did not agree with the {document_name} for {candidate}. {detail}"],
        fet_link("Open the review", lead, context["reviewId"],
                 FET_LETTER if document == LETTER_DOCUMENT else FET_COMPREHENSIVE),
        f"{name} did not agree with the {document_name} for {candidate}.",
        context["reviewId"],
    )]


def packet_ready(context):
    """L5: all three responses to the letter are in."""
    lead = fet_lead(context)

    if not lead:
        return []

    candidate = candidate_name(context)
    subject = f"The packet for {candidate} is ready to send"

    return [make_email(
        "L5", NOTIFICATION, lead, f"L5:review:{context['reviewId']}:{context['review']['lor_revised_at']}", subject,
        [
            f"All three responses to the letter for {candidate} are in. If the team needs to revise the letter or "
            "add an addendum, do that first. Then send the packet to the A&T committee by "
            f"{context['dates']['packetDue']}.",
        ],
        fet_link("Send the packet", lead, context["reviewId"], FET_PACKET),
        subject + ".",
        context["reviewId"],
    )]
