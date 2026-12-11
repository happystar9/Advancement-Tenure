import asyncio
from unittest.mock import AsyncMock

import pytest

from app.db import QueryResult
from app.errors import HttpError
from app.repositories.fet_forms import response_version_repository as versions


def run_in_fake_transaction(monkeypatch, packet_row):
    client = AsyncMock()
    client.query.side_effect = [QueryResult([packet_row], 1)]

    async def fake_transaction(callback):
        return await callback(client)

    monkeypatch.setattr(versions, "with_transaction", fake_transaction)

    return client


@pytest.mark.parametrize("packet_row", [
    {"fet_forward": True, "ended_early_at": None},
    {"fet_forward": False, "ended_early_at": "2026-11-01"},
])
def test_a_closed_packet_stops_a_response_write_before_anything_is_saved(monkeypatch, packet_row):
    client = run_in_fake_transaction(monkeypatch, packet_row)

    with pytest.raises(HttpError) as failure:
        asyncio.run(versions.submit_response(7, 3, "Text"))

    statements = [call.args[0] for call in client.query.await_args_list]
    assert failure.value.status_code == 409
    assert len(statements) == 1
    assert "FOR UPDATE" in statements[0]
