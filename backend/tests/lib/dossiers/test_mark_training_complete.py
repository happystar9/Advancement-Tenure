import asyncio
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.repositories.dossiers import dossier_lookup


def test_marks_the_latest_dossier_when_one_exists(monkeypatch):
    query = AsyncMock(return_value=QueryResult([{"id": 4}], 1))
    monkeypatch.setattr(dossier_lookup, "query", query)

    asyncio.run(dossier_lookup.mark_training_complete(12))

    assert query.await_count == 1
    assert query.await_args is not None
    sql, params = query.await_args.args
    assert "UPDATE dossier" in sql
    assert "training_completed" in sql
    assert params == [12]


def test_creates_a_dossier_when_the_faculty_member_has_none(monkeypatch):
    query = AsyncMock(side_effect=[
        QueryResult([], 0),
        QueryResult([], 1),
    ])
    monkeypatch.setattr(dossier_lookup, "query", query)

    asyncio.run(dossier_lookup.mark_training_complete(12))

    assert query.await_count == 2
    assert query.await_args is not None
    sql, params = query.await_args.args
    assert "INSERT INTO dossier" in sql
    assert "training_completed" in sql
    assert params == [12]
