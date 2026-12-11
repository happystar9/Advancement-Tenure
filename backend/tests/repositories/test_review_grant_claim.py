import asyncio

import pytest

from app.db import QueryResult
from app.repositories import review_folder_grants as grants

ROW = {"group_id": None, "folder_path": "dossiers/Ada", "status": "pending", "last_error": None, "share_attempts": 0}


def stub_query(monkeypatch, claim_rows):
    calls = []

    async def query(sql, params=None):
        calls.append((sql, params))
        return QueryResult(claim_rows if sql == grants.CLAIM_SQL else [], 1)

    monkeypatch.setattr(grants, "query", query)

    return calls


def sql_run(calls):
    return [sql for sql, _params in calls]


def test_busy_row_queues_a_resync_and_skips_sharepoint(monkeypatch):
    calls = stub_query(monkeypatch, [])
    seen = []

    async def callback(row):
        seen.append(row)

    assert asyncio.run(grants.claimed(4, callback)) is None
    assert seen == []
    assert sql_run(calls) == [grants.CLAIM_SQL, grants.REQUEST_RESYNC_SQL]


def test_finished_sync_saves_the_row_and_ends_the_claim(monkeypatch):
    calls = stub_query(monkeypatch, [dict(ROW)])

    async def callback(row):
        row["status"] = "active"

    asyncio.run(grants.claimed(4, callback))

    assert sql_run(calls) == [grants.CLAIM_SQL, grants.FINISH_SQL]
    assert calls[1][1][3] == "active"


def test_failed_sync_releases_the_claim(monkeypatch):
    calls = stub_query(monkeypatch, [dict(ROW)])

    async def callback(_row):
        raise RuntimeError("database went away")

    with pytest.raises(RuntimeError):
        asyncio.run(grants.claimed(4, callback))

    assert sql_run(calls) == [grants.CLAIM_SQL, grants.RELEASE_SQL]
