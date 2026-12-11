import asyncio
from unittest.mock import AsyncMock

import pytest

from app.db import QueryResult
from app.errors import HttpError
from app.lib.fet_forms import packet_lock


def test_message_names_why_the_packet_closed():
    assert packet_lock.packet_closed_message("packet", "agree or disagree") == (
        "Cannot agree or disagree after the FET packet is submitted"
    )
    assert packet_lock.packet_closed_message("ended", "agree or disagree") == (
        "Cannot agree or disagree after the review was ended early"
    )


def test_open_packet_does_not_raise(monkeypatch):
    monkeypatch.setattr(packet_lock, "find_packet_lock_reason", AsyncMock(return_value=None))

    asyncio.run(packet_lock.require_packet_open(7, "change a course observation"))
    assert asyncio.run(packet_lock.is_packet_closed(7)) is False


@pytest.mark.parametrize("reason", ["packet", "ended"])
def test_closed_packet_raises_409(monkeypatch, reason):
    monkeypatch.setattr(packet_lock, "find_packet_lock_reason", AsyncMock(return_value=reason))

    with pytest.raises(HttpError) as error:
        asyncio.run(packet_lock.require_packet_open(7, "change a course observation"))

    assert error.value.status_code == 409
    assert asyncio.run(packet_lock.is_packet_closed(7)) is True


def test_lock_packet_open_raises_inside_the_transaction_once_ended_early():
    client = AsyncMock()
    client.query.return_value = QueryResult([{"fet_forward": False, "ended_early_at": "2026-11-19"}], 1)

    with pytest.raises(HttpError) as error:
        asyncio.run(packet_lock.lock_packet_open(client, 7, "reopen a review"))

    assert str(error.value) == "Cannot reopen a review after the review was ended early"
