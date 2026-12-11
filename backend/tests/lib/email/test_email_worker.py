import asyncio
import smtplib
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from unittest.mock import AsyncMock

import pytest

from app.lib.email import email_worker as worker

CONFIG = {"host": "mailpit", "port": 1025, "sender": "no-reply@test"}
MONDAY_8AM = datetime(2027, 3, 15, 14, 0, tzinfo=timezone.utc)
MONDAY_6AM = datetime(2027, 3, 15, 12, 0, tzinfo=timezone.utc)
IMMEDIATE = {"id": 1, "recipient_email": "dana@example.edu", "subject": "Hello", "content": {"greeting": "Hi Dana,"}}


def summary_row(row_id, email, kind, name: str | None = "Dana"):
    return {
        "id": row_id, "recipient_email": email, "recipient_name": name, "kind": kind,
        "subject": f"subject {row_id}", "content": {"summaryLine": f"line {row_id}", "action": {"url": f"http://app/{row_id}"}},
    }


def lock(is_locked=True):
    @asynccontextmanager
    async def fake(_key):
        yield is_locked

    return fake


@pytest.fixture
def fakes(monkeypatch):
    names = [
        "send_email", "find_pending_immediate", "mark_message_sent", "mark_message_failed", "skip_pending_messages",
        "find_setting_overrides", "claim_summary_run", "finish_summary_run", "find_pending_summary",
        "create_summary", "mark_summary", "queue_daily_reminders",
    ]
    found = {name: AsyncMock() for name in names}
    found["find_pending_immediate"].return_value = [IMMEDIATE]
    found["find_setting_overrides"].return_value = {}
    found["claim_summary_run"].return_value = True
    found["find_pending_summary"].return_value = []
    found["create_summary"].side_effect = [101, 102]

    for name, mock in found.items():
        monkeypatch.setattr(worker, name, mock)

    monkeypatch.setattr(worker, "try_advisory_lock", lock())
    monkeypatch.setattr(worker, "smtp_config", lambda: CONFIG)
    monkeypatch.setattr(worker, "is_sending_enabled", lambda: True)
    monkeypatch.setenv("APP_BASE_URL", "http://app")

    return found


def test_sends_waiting_notifications_and_marks_them_sent(fakes):
    asyncio.run(worker.run_email_cycle(MONDAY_6AM))

    assert fakes["send_email"].await_args.args[1:3] == ("dana@example.edu", "Hello")
    fakes["mark_message_sent"].assert_awaited_once_with(1)
    fakes["claim_summary_run"].assert_not_awaited()


def test_a_failed_send_is_counted_for_another_try(fakes):
    fakes["send_email"].side_effect = smtplib.SMTPServerDisconnected("gone")

    asyncio.run(worker.run_email_cycle(MONDAY_6AM))

    assert fakes["mark_message_failed"].await_args.args[0] == 1
    assert fakes["mark_message_failed"].await_args.args[2] == worker.MAX_ATTEMPTS
    fakes["mark_message_sent"].assert_not_awaited()


def test_turned_off_records_everything_as_skipped(fakes, monkeypatch):
    monkeypatch.setattr(worker, "is_sending_enabled", lambda: False)

    asyncio.run(worker.run_email_cycle(MONDAY_8AM))

    fakes["send_email"].assert_not_awaited()
    assert fakes["skip_pending_messages"].await_count == 2
    fakes["finish_summary_run"].assert_awaited_once_with(date(2027, 3, 15))


def test_missing_smtp_settings_count_as_turned_off(fakes, monkeypatch):
    monkeypatch.setattr(worker, "smtp_config", lambda: None)

    asyncio.run(worker.run_email_cycle(MONDAY_6AM))

    fakes["send_email"].assert_not_awaited()
    fakes["skip_pending_messages"].assert_awaited_once()


def test_another_instance_holding_the_lock_means_this_one_does_nothing(fakes, monkeypatch):
    monkeypatch.setattr(worker, "try_advisory_lock", lock(False))

    asyncio.run(worker.run_email_cycle(MONDAY_8AM))

    fakes["find_pending_immediate"].assert_not_awaited()
    fakes["claim_summary_run"].assert_not_awaited()


def test_daily_summary_sends_one_email_per_person(fakes):
    fakes["find_pending_immediate"].return_value = []
    fakes["find_pending_summary"].return_value = [
        summary_row(1, "dana@example.edu", "reminder"),
        summary_row(2, "dana@example.edu", "notification"),
        summary_row(3, "riley@example.edu", "notification", name=None),
    ]

    asyncio.run(worker.run_email_cycle(MONDAY_8AM))

    assert [call.args[:3] for call in fakes["create_summary"].await_args_list] == [
        ("dana@example.edu", date(2027, 3, 15), [1, 2]),
        ("riley@example.edu", date(2027, 3, 15), [3]),
    ]
    first_subject = fakes["send_email"].await_args_list[0].args[2]
    assert first_subject == "Faculty Reviews: 1 to do, 1 update"
    assert [call.args for call in fakes["mark_summary"].await_args_list] == [(101, "sent"), (102, "sent")]
    fakes["finish_summary_run"].assert_awaited_once()


def test_summary_runs_once_a_day(fakes):
    fakes["claim_summary_run"].return_value = False

    asyncio.run(worker.run_email_cycle(MONDAY_8AM))

    fakes["find_pending_summary"].assert_not_awaited()
