import asyncio
from datetime import date
from unittest.mock import AsyncMock

from app.lib.email import reminder_run
from app.lib.email.email_settings import effective_settings
from tests.lib.email.sample_context import sample_context, with_review


def test_daily_run_queues_reminders_for_every_open_review(monkeypatch):
    late = with_review(sample_context(), submitted_at=None, aa_status=None)
    queued = AsyncMock()
    monkeypatch.setattr(reminder_run, "find_open_review_ids", AsyncMock(return_value=[7, 8]))
    monkeypatch.setattr(reminder_run, "load_review_context", AsyncMock(side_effect=[late, RuntimeError("broken")]))
    monkeypatch.setattr(reminder_run, "find_review_progress", AsyncMock(return_value={
        "letterUploadedAt": None, "comprehensiveSubmittedAt": None, "responderIds": set(),
    }))
    monkeypatch.setattr(reminder_run, "find_staff_by_role_name", AsyncMock(return_value=[{"firstName": "Amy", "email": "amy@example.edu"}]))
    monkeypatch.setattr(reminder_run, "queue_emails_quietly", queued)
    monkeypatch.setattr(reminder_run, "load_fet_needed_entries", AsyncMock(return_value=[]))
    monkeypatch.setattr(reminder_run, "find_deans_by_division", AsyncMock(return_value={}))

    count = asyncio.run(reminder_run.queue_daily_reminders(date(2027, 1, 18), effective_settings({})))

    codes = sorted(email["code"] for email in queued.await_args_list[-1].args[0])
    assert codes == ["A4", "C2", "E1", "E1"]
    assert count == 4


SEMESTERS = [{"starts_on": "2026-08-24", "ends_on": "2026-12-18"}, {"starts_on": "2027-01-11", "ends_on": "2027-05-07"}]
FORWARDED = {"at_forward": True, "at_changed_at": date(2027, 1, 4), "provost_forward": None}


def decided(**review):
    return with_review(sample_context(semesters=SEMESTERS), **{**FORWARDED, **review})


def run_with(monkeypatch, contexts):
    queued = AsyncMock()
    people = {"provost": [{"firstName": "Pat", "email": "provost@example.edu"}], "admin": [], "president": []}
    monkeypatch.setattr(reminder_run, "find_open_review_ids", AsyncMock(return_value=list(range(len(contexts)))))
    monkeypatch.setattr(reminder_run, "load_review_context", AsyncMock(side_effect=contexts))
    monkeypatch.setattr(reminder_run, "find_review_progress", AsyncMock(return_value={
        "letterUploadedAt": None, "comprehensiveSubmittedAt": None, "responderIds": set(),
    }))
    monkeypatch.setattr(reminder_run, "find_staff_by_role_name", AsyncMock(side_effect=lambda role: people[role]))
    monkeypatch.setattr(reminder_run, "queue_emails_quietly", queued)
    monkeypatch.setattr(reminder_run, "load_fet_needed_entries", AsyncMock(return_value=[]))
    monkeypatch.setattr(reminder_run, "find_deans_by_division", AsyncMock(return_value={}))

    asyncio.run(reminder_run.queue_daily_reminders(date(2027, 1, 18), effective_settings({})))

    return sorted(email["code"] for email in queued.await_args_list[-1].args[0])


def test_provost_hears_about_a_packet_still_waiting_on_a_choice(monkeypatch):
    assert run_with(monkeypatch, [decided(pres_approve=None)]) == ["O4"]


def test_a_president_denial_stops_every_reminder_even_without_a_provost_choice(monkeypatch):
    closed = decided(pres_approve=False, pres_changed_at=date(2027, 1, 12))

    assert run_with(monkeypatch, [closed]) == []


def test_a_president_decision_after_a_provost_silence_stops_reminders(monkeypatch):
    closed = decided(review_type="interim", pres_approve=True, pres_changed_at=date(2027, 1, 12))

    assert run_with(monkeypatch, [closed]) == []


def test_a_board_decision_stops_reminders(monkeypatch):
    closed = decided(
        pres_approve=False, pres_changed_at=date(2027, 1, 5), bot_approve=True, bot_changed_at=date(2027, 1, 8),
    )

    assert run_with(monkeypatch, [closed]) == []


def test_an_interim_default_recommend_keeps_reminders_until_its_semester_ends():
    in_grace = decided(review_type="interim", pres_approve=True, at_changed_at=date(2026, 11, 2))

    assert reminder_run.is_context_open(in_grace, date(2026, 12, 18)) is True
    assert reminder_run.is_context_open(in_grace, date(2026, 12, 21)) is False


def test_an_ended_review_is_closed():
    assert reminder_run.is_context_open(decided(ended_early_at=date(2027, 1, 6)), date(2027, 1, 18)) is False
