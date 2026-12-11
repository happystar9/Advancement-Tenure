import asyncio
from unittest.mock import ANY, AsyncMock

import pytest

from app.db import QueryResult
from app.errors import HttpError
from app.repositories.fet_teams import fet_review_write as repository


@pytest.fixture
def writer(monkeypatch):
    client = AsyncMock()
    client.query.return_value = QueryResult([], 1)

    async def transaction(callback):
        return await callback(client)

    consent = AsyncMock(side_effect=HttpError(409, "Faculty must opt in"))
    monkeypatch.setattr(repository, "with_transaction", transaction)
    monkeypatch.setattr(repository, "require_advancement_opt_in", consent)
    monkeypatch.setattr(repository, "sync_review_access", AsyncMock())
    monkeypatch.setattr(repository, "ensure_candidate_review", AsyncMock(return_value=42))
    monkeypatch.setattr(repository, "find_role_id", AsyncMock(return_value=4))
    monkeypatch.setattr(repository, "find_review_type_id", AsyncMock(return_value=3))
    monkeypatch.setattr(repository, "find_open_fet_review", AsyncMock(return_value=None))
    monkeypatch.setattr(repository, "replace_fet_members", AsyncMock())
    return consent


def save_team(review_type, is_create=True, is_type_change=False):
    return asyncio.run(repository.save_fet_team(
        review_id=None if is_create else 42, faculty_id=12, review_type=review_type,
        due_date="2027-04-15", lead_id=4, member_ids=[4, 5, 6],
        faculty_actor_id=7, staff_actor_id=None, is_create=is_create, is_type_change=is_type_change,
    ))


@pytest.mark.parametrize("review_type", ["advancement", "advancement_+_tenure", "advancement_+_interim"])
def test_every_new_advancement_track_requires_opt_in(writer, review_type):
    with pytest.raises(HttpError) as error:
        save_team(review_type)
    assert error.value.status_code == 409
    writer.assert_awaited_once_with(ANY, 12, None)


@pytest.mark.parametrize("review_type", ["tenure", "interim"])
def test_mandatory_reviews_can_start_without_advancement_opt_in(writer, review_type):
    assert save_team(review_type) == 42
    writer.assert_not_awaited()


def test_editing_an_existing_combined_interim_review_keeps_working(writer):
    assert save_team("advancement_+_interim", is_create=False) == 42
    writer.assert_not_awaited()


def test_switching_an_existing_review_to_advancement_requires_opt_in(writer):
    with pytest.raises(HttpError) as error:
        save_team("advancement", is_create=False, is_type_change=True)
    assert error.value.status_code == 409
    writer.assert_awaited_once_with(ANY, 12, 42)
