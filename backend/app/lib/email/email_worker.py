"""Sends queued emails from inside the backend process. Every minute it sends notifications
that go out right away; once each weekday at the summary time it sends one summary per
person. While sending is turned off, everything that comes due is recorded as skipped.
Only one backend instance works at a time."""

import asyncio
import logging
from datetime import datetime, timezone
from itertools import groupby

from app.db import try_advisory_lock
from app.lib.email.email_links import app_url, settings_url
from app.lib.email.email_schedule import summary_run_date
from app.lib.email.email_settings import effective_settings
from app.lib.email.email_templates import render_message, render_summary
from app.lib.email.reminder_run import queue_daily_reminders
from app.lib.email.send_email import is_sending_enabled, send_email, smtp_config
from app.repositories.email.email_message_repository import (
    claim_summary_run,
    create_summary,
    find_pending_immediate,
    find_pending_summary,
    finish_summary_run,
    mark_message_failed,
    mark_message_sent,
    mark_summary,
    skip_pending_messages,
)
from app.repositories.email.email_preference_repository import find_setting_overrides

EMAIL_LOCK_KEY = 4_206_003
CHECK_EVERY_SECONDS = 60
IMMEDIATE_BATCH = 50
MAX_ATTEMPTS = 3
DASHBOARD_PATH = "/home"

logger = logging.getLogger("app")


async def send_pending_immediate(config):
    settings_link = settings_url()

    for row in await find_pending_immediate(IMMEDIATE_BATCH):
        text, html = render_message(row["content"], settings_link)

        try:
            await send_email(config, row["recipient_email"], row["subject"], text, html)
        except OSError as error:
            logger.warning("Email %s could not be sent: %s", row["id"], error)
            await mark_message_failed(row["id"], error, MAX_ATTEMPTS)
            continue

        await mark_message_sent(row["id"])


def summary_item(row):
    """A reminder shows its details under its line; a notification shows just its line."""
    content = row["content"] or {}
    action = content.get("action") or {}
    detail = (content.get("paragraphs") or []) if row["kind"] == "reminder" else []

    return {"line": content.get("summaryLine") or row["subject"], "url": action.get("url"), "detail": detail}


async def send_one_summary(config, recipient_email, rows, run_date):
    summary_id = await create_summary(recipient_email, run_date, [row["id"] for row in rows])

    if summary_id is None:
        return

    first_name = next((row["recipient_name"] for row in rows if row["recipient_name"]), None)
    attention = [summary_item(row) for row in rows if row["kind"] == "reminder"]
    updates = [summary_item(row) for row in rows if row["kind"] != "reminder"]
    subject, text, html = render_summary(first_name, attention, updates, app_url(DASHBOARD_PATH), settings_url())

    try:
        await send_email(config, recipient_email, subject, text, html)
    except OSError as error:
        logger.warning("Daily summary %s could not be sent: %s", summary_id, error)
        await mark_summary(summary_id, "failed", str(error)[:500])
        return

    await mark_summary(summary_id, "sent")


async def send_summaries(config, run_date, now):
    rows = await find_pending_summary(datetime.now(timezone.utc))

    for recipient_email, group in groupby(rows, key=lambda row: row["recipient_email"]):
        await send_one_summary(config, recipient_email, list(group), run_date)


async def run_daily(config, run_date, now, settings):
    """Today's run: queue today's reminders, then send the summaries. `config` is None while
    sending is turned off, and then everything is recorded as skipped."""
    try:
        await queue_daily_reminders(run_date, settings)
    except Exception as error:
        logger.warning("Could not queue today's reminders: %s", error)

    if config:
        await send_summaries(config, run_date, now)
    else:
        await skip_pending_messages()

    await finish_summary_run(run_date)


async def run_email_cycle(now=None):
    now = now or datetime.now(timezone.utc)
    config = smtp_config()
    is_enabled = is_sending_enabled() and config is not None

    async with try_advisory_lock(EMAIL_LOCK_KEY) as is_locked:
        if not is_locked:
            return

        if is_enabled:
            await send_pending_immediate(config)
        else:
            await skip_pending_messages()

        settings = effective_settings(await find_setting_overrides())
        run_date = summary_run_date(now, settings["summary_time"])

        if run_date and await claim_summary_run(run_date):
            await run_daily(config if is_enabled else None, run_date, now, settings)


async def email_worker():
    while True:
        try:
            await run_email_cycle()
        except Exception as error:
            logger.warning("Email run failed, trying again in a minute: %s", error)

        await asyncio.sleep(CHECK_EVERY_SECONDS)
