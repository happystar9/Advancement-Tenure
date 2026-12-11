import asyncio
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock

import pytest

from app.lib.email import review_notifications as notify
from tests.lib.email.sample_context import member, sample_context


@pytest.fixture
def queued(monkeypatch):
    queue = AsyncMock()
    monkeypatch.setattr(notify, "queue_emails_quietly", queue)
    monkeypatch.setattr(notify, "load_review_context", AsyncMock(return_value=sample_context()))

    return queue


def codes(queue):
    return [email["code"] for email in queue.await_args.args[0]]


def test_new_team_tells_the_candidate_and_members(queued):
    asyncio.run(notify.notify_team_saved(7))

    assert codes(queued) == ["C1", "F1", "F1", "F2", "F2"]


class FakeTransaction:
    """Records whether a savepoint was rolled back because something inside it failed."""

    def __init__(self):
        self.rolled_back = []

    @asynccontextmanager
    async def savepoint(self):
        try:
            yield
        except Exception:
            self.rolled_back.append(True)
            raise


def test_disagreeing_with_the_letter_queues_the_leads_email_in_the_votes_transaction(monkeypatch):
    client = FakeTransaction()
    context = sample_context(fet=[member(4, "Sam", "Ortiz", True, True, None), member(5, "Jordan", "Lee", False, False, None)])
    load = AsyncMock(return_value=context)
    queue_one = AsyncMock()
    monkeypatch.setattr(notify, "load_review_context", load)
    monkeypatch.setattr(notify, "queue_email", queue_one)

    asyncio.run(notify.notify_letter_marked(client, 7, 50, "disagreed"))

    load.assert_awaited_once_with(7, client)
    assert [call.args[0]["code"] for call in queue_one.await_args_list] == ["L3"]
    assert all(call.args[1] is client for call in queue_one.await_args_list)
    assert client.rolled_back == []


def test_a_failed_vote_email_rolls_back_only_its_savepoint(monkeypatch):
    client = FakeTransaction()
    monkeypatch.setattr(notify, "load_review_context", AsyncMock(side_effect=RuntimeError("database down")))

    asyncio.run(notify.notify_comprehensive_marked(client, 7, 50, "agreed"))

    assert client.rolled_back == [True]


def test_the_third_response_also_tells_the_lead_the_packet_is_ready(queued, monkeypatch):
    monkeypatch.setattr(notify, "find_submitted_response_authors", AsyncMock(return_value=[{}, {}, {}]))

    asyncio.run(notify.notify_response_submitted(7, "chair", {"id": 2, "firstName": "Casey", "lastName": "Lin"}))

    assert codes(queued)[-1] == "L5"
    assert "CD4" in codes(queued)


def test_an_admin_writing_a_response_sends_nothing(queued):
    asyncio.run(notify.notify_response_submitted(7, "admin", {"id": 9}))

    queued.assert_not_awaited()


def test_a_lookup_failure_never_reaches_the_request(queued, monkeypatch):
    monkeypatch.setattr(notify, "load_review_context", AsyncMock(side_effect=RuntimeError("database down")))

    asyncio.run(notify.notify_letter_shared(7))

    queued.assert_not_awaited()
