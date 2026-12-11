import asyncio
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.repositories.banner.banner_field_sync import write_faculty_field
from app.repositories.table.board_review_close import is_board_outcome_change


class FakeClient:
    def __init__(self, current):
        self.query = AsyncMock(side_effect=self._answer)
        self._current = current

    async def _answer(self, sql, params):
        if sql.startswith("SELECT"):
            return QueryResult([self._current], 1)

        if "UPDATE review" in sql:
            return QueryResult([{"id": 98}], 1)

        return QueryResult([], 1)


def _ran_review_close(client):
    return any("UPDATE review" in call.args[0] for call in client.query.await_args_list)


def test_a_new_rank_closes_reviews_waiting_on_the_board():
    client = FakeClient({"rank": "Assistant Professor"})

    asyncio.run(write_faculty_field(client, 123, "rank", "Associate Professor"))

    assert _ran_review_close(client)
    close_call = client.query.await_args_list[-1]
    assert "bot_approve = TRUE" in close_call.args[0]
    assert close_call.args[1][0] == 123
    assert "interim" not in close_call.args[1][1]


def test_a_new_tenure_status_closes_reviews_waiting_on_the_board():
    client = FakeClient({"tenure_status": "On Track"})

    asyncio.run(write_faculty_field(client, 123, "tenure_status", "Tenured"))

    assert _ran_review_close(client)


def test_saving_the_same_rank_leaves_reviews_open():
    client = FakeClient({"rank": "Associate Professor"})

    asyncio.run(write_faculty_field(client, 123, "rank", "Associate Professor"))

    assert not _ran_review_close(client)


def test_other_fields_never_close_reviews():
    client = FakeClient({})

    asyncio.run(write_faculty_field(client, 123, "department", "Biology"))

    assert not _ran_review_close(client)
    assert client.query.await_count == 1


def test_board_outcome_change_treats_blank_and_missing_as_the_same():
    assert is_board_outcome_change("rank", None, "") is False
    assert is_board_outcome_change("rank", None, "Professor") is True
    assert is_board_outcome_change("department", "Math", "Biology") is False
