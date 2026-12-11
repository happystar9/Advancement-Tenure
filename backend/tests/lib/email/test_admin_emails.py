import asyncio
from unittest.mock import AsyncMock

from app.lib.email import admin_emails

FACULTY = {"firstName": "Riley", "lastName": "Park", "department": "English"}
ADMINS = [
    {"firstName": "Amy", "email": "amy@example.edu"},
    {"firstName": "Sam", "email": "sam@example.edu"},
]


def test_dossier_submitted_goes_to_every_admin(monkeypatch):
    monkeypatch.setenv("APP_BASE_URL", "http://app")

    emails = admin_emails.dossier_submitted_emails(ADMINS, FACULTY, "advancement_+_tenure", 4, "2027-01-08")

    assert [email["recipient"]["email"] for email in emails] == ["amy@example.edu", "sam@example.edu"]
    first = emails[0]
    assert first["code"] == "A1" and first["kind"] == "notification"
    assert first["subject"] == "Dossier submitted: Riley Park (English)"
    assert first["content"]["greeting"] == "Hi Amy,"
    assert "advancement and tenure review" in first["content"]["paragraphs"][0]
    assert first["content"]["action"]["url"] == "http://app/open?as=admin&to=%2Fhome%3Fview%3Ddossiers"
    assert first["dedupeKey"] == "A1:dossier:4:2027-01-08"


def test_admin_lookup_failure_never_breaks_the_submit(monkeypatch):
    monkeypatch.setattr(admin_emails, "find_staff_by_role_name", AsyncMock(side_effect=RuntimeError("down")))
    queued = AsyncMock()
    monkeypatch.setattr(admin_emails, "queue_emails_quietly", queued)

    asyncio.run(admin_emails.queue_dossier_submitted(FACULTY, "tenure", 4, "2027-01-08"))

    queued.assert_not_awaited()
