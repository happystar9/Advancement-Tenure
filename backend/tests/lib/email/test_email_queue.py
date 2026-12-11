import asyncio
from unittest.mock import AsyncMock

from app.lib.email import email_queue as queue

EMAIL = {
    "code": "A1",
    "kind": queue.NOTIFICATION,
    "recipient": {"email": " Dana@Example.EDU ", "firstName": "Dana"},
    "dedupeKey": "A1:dossier:4:2027-01-08",
    "subject": "Dossier submitted",
    "content": {"greeting": "Hi Dana,"},
    "reviewId": 9,
}


def fakes(monkeypatch, delivery="immediate", is_departed=False):
    found = {
        "insert": AsyncMock(return_value=11),
        "delivery": AsyncMock(return_value=delivery),
        "departed": AsyncMock(return_value=is_departed),
    }
    monkeypatch.setattr(queue, "insert_message", found["insert"])
    monkeypatch.setattr(queue, "find_delivery", found["delivery"])
    monkeypatch.setattr(queue, "is_departed_email", found["departed"])

    return found


def test_notification_follows_the_persons_choice_and_dedupes_per_address(monkeypatch):
    found = fakes(monkeypatch, delivery="summary")

    assert asyncio.run(queue.queue_email(EMAIL)) == 11

    saved = found["insert"].await_args_list[-1].args[0]
    assert saved["recipientEmail"] == "dana@example.edu"
    assert saved["delivery"] == "summary"
    assert saved["dedupeKey"] == "A1:dossier:4:2027-01-08:dana@example.edu"
    assert saved["reviewId"] == 9


def test_reminders_always_go_in_the_summary(monkeypatch):
    found = fakes(monkeypatch, delivery="immediate")

    asyncio.run(queue.queue_email({**EMAIL, "kind": queue.REMINDER}))

    assert found["insert"].await_args_list[-1].args[0]["delivery"] == "summary"
    found["delivery"].assert_not_awaited()


def test_no_address_means_nothing_is_queued(monkeypatch):
    found = fakes(monkeypatch)

    assert asyncio.run(queue.queue_email({**EMAIL, "recipient": {"email": "  "}})) is None
    found["insert"].assert_not_awaited()


def test_nothing_is_queued_for_someone_who_left_the_college(monkeypatch):
    found = fakes(monkeypatch, is_departed=True)

    assert asyncio.run(queue.queue_email({**EMAIL, "kind": queue.REMINDER})) is None
    found["departed"].assert_awaited_once_with("dana@example.edu", None)
    found["insert"].assert_not_awaited()


def test_quiet_queueing_keeps_going_after_a_failure(monkeypatch):
    found = fakes(monkeypatch)
    found["insert"].side_effect = [RuntimeError("database down"), 12]

    asyncio.run(queue.queue_emails_quietly([EMAIL, {**EMAIL, "dedupeKey": "other"}]))

    assert found["insert"].await_count == 2
