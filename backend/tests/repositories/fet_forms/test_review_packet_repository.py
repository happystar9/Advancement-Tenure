import asyncio
from unittest.mock import AsyncMock

import pytest

from app.db import QueryResult
from app.repositories.fet_forms import review_packet_repository as packets

OPEN = {"fet_forward": False, "ended_early_at": None}
SUBMITTED = {"fet_forward": True, "ended_early_at": None}
ENDED = {"fet_forward": False, "ended_early_at": "2026-11-19T18:00:00Z"}


def stub_query(monkeypatch, rows):
    run = AsyncMock(return_value=QueryResult(rows, len(rows)))
    monkeypatch.setattr(packets, "query", run)

    return run


def test_missing_review_has_no_packet_state(monkeypatch):
    stub_query(monkeypatch, [])

    assert asyncio.run(packets.find_packet_submitted(7)) is None
    assert asyncio.run(packets.is_packet_submitted(7)) is False
    assert asyncio.run(packets.find_packet_lock_reason(7)) is None


def test_packet_submitted_follows_fet_forward(monkeypatch):
    run = stub_query(monkeypatch, [SUBMITTED])

    assert asyncio.run(packets.find_packet_submitted(7)) is True
    assert asyncio.run(packets.is_packet_submitted(7)) is True
    call = run.await_args
    assert call is not None
    assert call.args == ("SELECT fet_forward, ended_early_at FROM review WHERE id = $1", [7])


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        (OPEN, None),
        (SUBMITTED, "packet"),
        (ENDED, "ended"),
        ({**ENDED, "fet_forward": True}, "packet"),
    ],
)
def test_lock_reason_closes_on_submit_or_ended_early(monkeypatch, row, reason):
    stub_query(monkeypatch, [row])

    assert asyncio.run(packets.find_packet_lock_reason(7)) == reason


def test_lock_packet_row_locks_the_review_for_update():
    client = AsyncMock()
    client.query.return_value = QueryResult([ENDED], 1)

    assert asyncio.run(packets.lock_packet_row(client, 7)) == "ended"
    call = client.query.await_args
    assert call is not None
    assert call.args == ("SELECT fet_forward, ended_early_at FROM review WHERE id = $1 FOR UPDATE", [7])
