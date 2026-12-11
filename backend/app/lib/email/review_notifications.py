"""Queues the notifications for each step of a review. Handlers call these after their change
is saved. None of them ever fails the request: a problem is logged and the step goes on."""

import logging
import time

from app.lib.email import admin_emails, candidate_emails, chair_dean_emails, decision_emails, fet_emails
from app.lib.email.email_queue import queue_email, queue_emails_quietly
from app.lib.email.review_context import load_review_context
from app.repositories.fet_forms.letter_response_repository import find_submitted_response_authors
from app.repositories.people.staff_repository import find_staff_by_role_name

APPROVED = "approved"
DISAGREED = "disagreed"
STAGE_AT = ("at", "A&T committee review")
STAGE_PROVOST = ("provost", "Provost and President review")

logger = logging.getLogger("app")


def _event_key():
    """Tells apart repeats of an event that can really happen more than once, like a new letter upload."""
    return str(time.time_ns())


async def _queue_for_review(review_id, event, build):
    try:
        context = await load_review_context(review_id)

        if context:
            await queue_emails_quietly(await build(context))
    except Exception:
        logger.exception("Could not queue %s emails for review %s", event, review_id)


async def _queue_in_transaction(client, review_id, event, build):
    """Queues inside the caller's transaction, so the emails commit with its change or not at all.
    The savepoint keeps a problem here from undoing that change."""
    try:
        async with client.savepoint():
            context = await load_review_context(review_id, client)

            if context:
                for email in await build(context):
                    await queue_email(email, client)
    except Exception:
        logger.exception("Could not queue %s emails for review %s", event, review_id)


def _member_by_fac_review(context, fac_review_id):
    return next((member for member in context["fet"] if member["facReviewId"] == fac_review_id), None)


async def notify_team_saved(review_id):
    """C1 and F1 when a team is created or changed. Repeats are dropped by the queue,
    so only new members, or a member whose role changed, hear again."""
    async def build(context):
        emails = [
            *candidate_emails.review_started(context),
            *fet_emails.added_to_team(context),
        ]

        if context["review"]["aa_status"] == APPROVED:
            emails += fet_emails.dossier_ready(context, context["review"]["submitted_at"])

        return emails

    await _queue_for_review(review_id, "team", build)


async def notify_dossier_decision(review_id, decision, note, submitted_at):
    """C3 when Academic Affairs returns the dossier; C4 and F2 when it approves it."""
    async def build(context):
        if decision == "return":
            return candidate_emails.dossier_returned(context, note, submitted_at)

        if decision == "approve":
            return [*candidate_emails.dossier_approved(context, submitted_at), *fet_emails.dossier_ready(context, submitted_at)]

        return []

    await _queue_for_review(review_id, "dossier decision", build)


async def notify_letter_uploaded(review_id, uploader_id, is_revised):
    async def build(context):
        return fet_emails.letter_uploaded(context, uploader_id, is_revised, _event_key())

    await _queue_for_review(review_id, "letter upload", build)


async def notify_letter_marked(client, review_id, fac_review_id, status):
    """L3 when a member disagrees with the letter; L2 once the whole team has marked it.
    Runs inside the transaction that saves the mark."""
    async def build(context):
        member = _member_by_fac_review(context, fac_review_id)
        emails = list(fet_emails.team_ready(context))

        if member and status == DISAGREED:
            emails += fet_emails.member_disagreed(context, member["id"], fet_emails.LETTER_DOCUMENT)

        return emails

    await _queue_in_transaction(client, review_id, "letter mark", build)


async def notify_member_dissent(review_id, member_id, document):
    """L3 when a member uploads their own letter or files their own Comprehensive Review."""
    async def build(context):
        return fet_emails.member_disagreed(context, member_id, document)

    await _queue_for_review(review_id, "dissent", build)


async def notify_comprehensive_submitted(review_id, submitter_id):
    async def build(context):
        return fet_emails.comprehensive_ready(context, submitter_id, _event_key())

    await _queue_for_review(review_id, "comprehensive review", build)


async def notify_comprehensive_marked(client, review_id, fac_review_id, status):
    """L3 when a member disagrees with the Comprehensive Review; L2 once the whole team is done.
    Runs inside the transaction that saves the mark."""
    async def build(context):
        member = _member_by_fac_review(context, fac_review_id)
        emails = list(fet_emails.team_ready(context))

        if member and status == DISAGREED:
            emails += fet_emails.member_disagreed(context, member["id"], fet_emails.COMPREHENSIVE_DOCUMENT)

        return emails

    await _queue_in_transaction(client, review_id, "comprehensive mark", build)


async def notify_letter_shared(review_id):
    async def build(context):
        return [*candidate_emails.letter_shared(context), *chair_dean_emails.letter_ready_for_response(context)]

    await _queue_for_review(review_id, "letter shared", build)


async def notify_response_submitted(review_id, responder_kind, responder, revision_id=None):
    """CD4 to everyone but the responder; L5 to the lead once all three responses are in.
    revision_id marks a new version of a response that was already submitted."""
    if responder_kind not in chair_dean_emails.RESPONDER_TITLES:
        return

    async def build(context):
        done = len(await find_submitted_response_authors(review_id))
        name = f"{responder.get('firstName') or ''} {responder.get('lastName') or ''}".strip()
        emails = chair_dean_emails.response_submitted(
            context, responder_kind, responder.get("id"), name, done, revision_id=revision_id,
        )

        if done >= 3:
            emails += fet_emails.packet_ready(context)

        return emails

    await _queue_for_review(review_id, "response", build)


async def notify_packet_sent_to_at(review_id):
    """O1 to the A&T committee, A3 to the admins who record its recommendation, and C8 to the candidate."""
    async def build(context):
        committee = await find_staff_by_role_name("atc")
        admins = await find_staff_by_role_name("admin")

        return [
            *admin_emails.packet_ready_for_at(committee, context),
            *admin_emails.packet_sent_to_at(admins, context, _event_key()),
            *candidate_emails.stage_changed(context, *STAGE_AT),
        ]

    await _queue_for_review(review_id, "packet to A&T", build)


async def notify_sent_to_provost(review_id):
    """C8 to the candidate; O2 to the Provost and O3 to the President, who get the packet together."""
    async def build(context):
        provosts = await find_staff_by_role_name("provost")
        presidents = await find_staff_by_role_name("president")

        return [
            *candidate_emails.stage_changed(context, *STAGE_PROVOST),
            *decision_emails.packet_sent(provosts, presidents, context, _event_key()),
        ]

    await _queue_for_review(review_id, "sent to Provost", build)


async def notify_provost_declined(review_id):
    """O3 to the President when the Provost marks Do not recommend."""
    async def build(context):
        return decision_emails.provost_declined(await find_staff_by_role_name("president"), context, _event_key())

    await _queue_for_review(review_id, "Provost decision", build)


async def notify_provost_recommended(review_id):
    """O3 to the President when the Provost marks Recommend on a packet A&T did not recommend."""
    async def build(context):
        return decision_emails.provost_recommended(await find_staff_by_role_name("president"), context, _event_key())

    await _queue_for_review(review_id, "Provost recommendation", build)
