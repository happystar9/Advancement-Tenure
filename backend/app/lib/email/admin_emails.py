"""Emails to Academic Affairs admins and the A&T committee."""

import logging

from app.lib.email.email_destinations import ADMIN_DOSSIERS, ADMIN_FORWARDING, ADMIN_ROLE, ATC_ROLE, ROLE_HOME, link
from app.lib.email.email_queue import NOTIFICATION, queue_emails_quietly
from app.lib.email.email_words import greeting, make_email, person_with_department, recipient, review_type_label
from app.lib.email.review_context import candidate_name
from app.repositories.people.staff_repository import find_staff_by_role_name


logger = logging.getLogger("app")


def dossier_submitted_emails(admins, faculty, review_type, dossier_id, submitted_at):
    """A1: one email per admin when a candidate submits a dossier that needs approval."""
    candidate = person_with_department(faculty)
    label = review_type_label(review_type)
    subject = f"Dossier submitted: {candidate}"
    action = link("Review the dossier", ADMIN_ROLE, ADMIN_DOSSIERS)

    return [
        {
            "code": "A1",
            "kind": NOTIFICATION,
            "recipient": recipient(admin),
            "dedupeKey": f"A1:dossier:{dossier_id}:{submitted_at}",
            "subject": subject,
            "content": {
                "greeting": greeting(admin),
                "paragraphs": [
                    f"{candidate} submitted their dossier for their {label} review. "
                    "The FET cannot open it until you approve it.",
                ],
                "action": action,
                "summaryLine": f"{candidate} submitted their dossier for approval.",
            },
        }
        for admin in admins
    ]


def packet_sent_to_at(admins, context, sent_at):
    """A3: the FET sent its packet to the A&T committee. An admin records the committee's
    recommendation after it meets. `sent_at` tells a packet sent again apart from the first."""
    candidate = candidate_name(context)
    subject = f"Packet sent to A&T: {candidate}"

    return [
        make_email(
            "A3", NOTIFICATION, admin, f"A3:review:{context['reviewId']}:{sent_at}", subject,
            [
                f"The FET for {candidate} ({context['reviewType']}) sent its packet to the A&T committee.",
                "After the committee meets, record its recommendation and send the packet to the Provost. "
                "The A&T letter is optional, but the committee can't add or change it after you send, "
                "so wait for it if they plan to upload one. Sending also ends FET access.",
            ],
            link("Open the packet", ADMIN_ROLE, ADMIN_FORWARDING),
            f"The packet for {candidate} is with the A&T committee and will need its recommendation recorded.",
            context["reviewId"],
        )
        for admin in admins
    ]


def packet_ready_for_at(committee, context):
    """O1: the FET sent its packet to the A&T committee."""
    candidate = candidate_name(context)
    subject = f"New packet for the A&T committee: {candidate}"

    return [
        make_email(
            "O1", NOTIFICATION, member, f"O1:review:{context['reviewId']}", subject,
            [
                f"The FET for {candidate} ({context['reviewType']}) sent its packet to the A&T committee. "
                "It is now in your current packets.",
            ],
            link("Open the packet", ATC_ROLE, ROLE_HOME),
            f"The FET sent the packet for {candidate} to the A&T committee.",
            context["reviewId"],
        )
        for member in committee
    ]


async def queue_dossier_submitted(faculty, review_type, dossier_id, submitted_at):
    """Never fails the dossier submit. A problem is logged instead."""
    try:
        admins = await find_staff_by_role_name("admin")
    except Exception:
        logger.exception("Could not look up admins for the email about dossier %s", dossier_id)
        return

    await queue_emails_quietly(dossier_submitted_emails(admins, faculty, review_type, dossier_id, submitted_at))
