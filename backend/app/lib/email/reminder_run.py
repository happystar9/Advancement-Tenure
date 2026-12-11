"""Queues today's reminders for every review still in progress. Runs once each weekday just
before the daily summaries go out, so everything queued here lands in today's summary."""

import logging

from app.lib.email import reminders_fet, reminders_oversight, reminders_review
from app.lib.email.advancement_emails import advancement_emails
from app.lib.email.fet_needed import fet_needed_reminders, load_fet_needed_entries
from app.lib.email.email_queue import queue_emails_quietly
from app.lib.email.review_context import load_review_context
from app.lib.fet_forms.recommendation_letter import LETTER_CATEGORY
from app.lib.dossiers.dossier_finished import is_review_open
from app.lib.review_types import FET_REVIEW_TYPES
from app.repositories.email.review_people_repository import (
    find_deans_by_division,
    find_open_review_ids,
    find_review_progress,
)
from app.repositories.people.staff_repository import find_staff_by_role_name

logger = logging.getLogger("app")


def review_reminders(context, progress, today, settings, admins):
    """Every reminder for one review that falls on `today`."""
    return [
        *reminders_review.dossier_due(context, today, settings),
        *reminders_review.candidate_response_due(context, progress, today, settings),
        *reminders_review.chair_dean_response_due(context, progress, today, settings),
        *reminders_fet.observation_due(context, today, settings),
        *reminders_fet.agreement_needed(context, progress, today, settings),
        *reminders_fet.access_ending(context, today, settings),
        *reminders_fet.letter_due(context, today, settings),
        *reminders_fet.packet_due(context, progress, today, settings),
        *reminders_fet.response_window_closed(context, progress, today),
        *reminders_oversight.dossier_behind(context, today, settings, admins),
        *reminders_oversight.fet_behind(context, progress, today, settings, admins),
    ]


def is_context_open(context, today):
    """A closed review (final decision, Board decision, or ended early) gets no more reminders."""
    return is_review_open(context["review"], context.get("semesters", ()), today)


async def _load_open_reviews(today):
    loaded = []

    for review_id in await find_open_review_ids(FET_REVIEW_TYPES):
        try:
            context = await load_review_context(review_id)

            if context and is_context_open(context, today):
                loaded.append((context, await find_review_progress(review_id, LETTER_CATEGORY)))
        except Exception:
            logger.exception("Skipping reminders for review %s", review_id)

    return loaded


async def _fet_needed(today, settings):
    return fet_needed_reminders(await load_fet_needed_entries(), await find_deans_by_division(), today, settings)


async def _quietly(name, pending):
    """One kind of email failing never stops the rest of today's run."""
    try:
        return await pending
    except Exception:
        logger.exception("Skipping %s emails today", name)
        return []


async def queue_daily_reminders(today, settings):
    reviews = await _load_open_reviews(today)
    admins = await find_staff_by_role_name("admin")
    people_by_role = {role: await find_staff_by_role_name(role) for role in ("provost", "president")}
    contexts = [context for context, _progress in reviews]
    overdue_by_review = [reminders_oversight.overdue_steps(context, progress, today) for context, progress in reviews]
    overdue = [line for lines in overdue_by_review for line in lines]
    emails = []

    for context, progress in reviews:
        try:
            emails += review_reminders(context, progress, today, settings, admins)
        except Exception:
            logger.exception("Skipping reminders for review %s", context["reviewId"])

    emails += reminders_oversight.dossiers_waiting(contexts, today, admins)
    emails += reminders_oversight.overdue_summary(overdue, sum(1 for lines in overdue_by_review if lines), today, admins)
    emails += reminders_oversight.decisions_needed(contexts, today, settings, people_by_role)
    emails += await _quietly("faculty needing an FET", _fet_needed(today, settings))
    emails += await _quietly("advancement eligibility", advancement_emails(today, settings))

    await queue_emails_quietly(emails)

    return len(emails)
