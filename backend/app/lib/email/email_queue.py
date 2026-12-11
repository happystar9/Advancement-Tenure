"""Queues notification and reminder emails. Reminders always go in the daily summary;
notifications follow each person's choice of right away or the summary."""

import logging

from app.repositories.email.email_message_repository import insert_message
from app.repositories.email.email_preference_repository import SUMMARY, find_delivery
from app.repositories.people.departed_faculty import is_departed_email

NOTIFICATION = "notification"
REMINDER = "reminder"

logger = logging.getLogger("app")


async def queue_email(email, client=None):
    """Queues one email for one person. `email` has code, kind, recipient {email, firstName},
    subject, content, dedupeKey and optionally reviewId. Returns the new id, or None when
    there is no address, the person left the college, or the same email was already queued."""
    address = str((email.get("recipient") or {}).get("email") or "").strip().lower()

    if not address or await is_departed_email(address, client):
        return None

    kind = email["kind"]
    delivery = SUMMARY if kind == REMINDER else await find_delivery(address, client)

    return await insert_message({
        "dedupeKey": f"{email['dedupeKey']}:{address}",
        "emailCode": email["code"],
        "kind": kind,
        "delivery": delivery,
        "recipientEmail": address,
        "recipientName": (email.get("recipient") or {}).get("firstName"),
        "reviewId": email.get("reviewId"),
        "subject": email["subject"],
        "content": email["content"],
    }, client)


async def queue_emails_quietly(emails):
    """Queues several emails without ever failing the request that triggered them. A
    problem is logged and the rest are still queued."""
    for email in emails:
        try:
            await queue_email(email)
        except Exception:
            logger.exception("Could not queue email %s (%s)", email.get("code"), email.get("dedupeKey"))
