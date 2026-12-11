import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.repositories.fet_forms import course_observation_repository as repository


class ObservationStore:
    def __init__(self, status):
        self.status = status
        self.queries = []

    async def transaction(self, work):
        return await work(self)

    async def query(self, sql, params):
        sql = " ".join(sql.split())
        self.queries.append(sql)

        if sql.startswith("UPDATE course_observation"):
            if "status = 'draft'" in sql and self.status != "draft":
                return SimpleNamespace(rows=[])

            self.status = "submitted"

            return SimpleNamespace(rows=[{"id": params[1], "doc_id": 9}])

        return SimpleNamespace(rows=[])


def _use_store(monkeypatch, store):
    find_row = AsyncMock(side_effect=lambda row_id: {"id": row_id, "status": store.status})
    monkeypatch.setattr(repository, "with_transaction", store.transaction)
    monkeypatch.setattr(repository, "find_by_id", find_row)

    return find_row


def test_submitting_a_draft_marks_its_files_after_the_status_changes(monkeypatch):
    store = ObservationStore("draft")
    find_row = _use_store(monkeypatch, store)

    row = asyncio.run(repository.submit_row({"id": 4, "doc_id": 9}, 6))

    assert store.status == "submitted"
    assert store.queries[0].startswith("UPDATE course_observation")
    assert [sql.startswith("UPDATE doc") for sql in store.queries[1:]] == [True, True]
    find_row.assert_awaited_once_with(4)
    assert row["status"] == "submitted"


def test_submitting_an_observation_that_is_no_longer_a_draft_is_a_conflict(monkeypatch):
    store = ObservationStore("submitted")
    _use_store(monkeypatch, store)

    with pytest.raises(HttpError) as error:
        asyncio.run(repository.submit_row({"id": 4, "doc_id": 9}, 6))

    assert error.value.status_code == 409
    assert len(store.queries) == 1
