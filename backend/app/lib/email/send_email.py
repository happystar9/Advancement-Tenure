"""Sends one email over SMTP. Locally that is the Mailpit container, which catches every
message instead of delivering it."""

import asyncio
import os
import smtplib
from email.message import EmailMessage

DEFAULT_FROM = "no-reply@facultyreviews.local"
SMTP_TIMEOUT_SECONDS = 10
TRUE_VALUES = {"1", "true", "yes", "on"}


def is_sending_enabled():
    """EMAIL_SENDING_ENABLED turns sending on. Anything else, including unset, keeps it off."""
    return os.environ.get("EMAIL_SENDING_ENABLED", "").strip().lower() in TRUE_VALUES


def smtp_config():
    """The SMTP target, or None when email is not set up."""
    host = os.environ.get("SMTP_HOST", "").strip()
    port = os.environ.get("SMTP_PORT", "").strip()

    if not host or not port.isdigit():
        return None

    return {
        "host": host,
        "port": int(port),
        "sender": os.environ.get("EMAIL_FROM", "").strip() or DEFAULT_FROM,
    }


def build_message(sender, to, subject, text, html=None):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = to
    message["Subject"] = subject
    message.set_content(text)

    if html:
        message.add_alternative(html, subtype="html")

    return message


def _send(config, message):
    with smtplib.SMTP(config["host"], config["port"], timeout=SMTP_TIMEOUT_SECONDS) as smtp:
        smtp.send_message(message)


async def send_email(config, to, subject, text, html=None):
    message = build_message(config["sender"], to, subject, text, html)

    await asyncio.to_thread(_send, config, message)
