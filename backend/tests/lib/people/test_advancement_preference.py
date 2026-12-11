import asyncio
from datetime import date, datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from app.db import QueryResult
from app.errors import HttpError
from app.repositories.people import advancement_preference_repository as repository


def faculty_row(**changes):
    return {
        "id": 12, "rank": "Assistant Professor", "advancement_opt_in": None,
        "advancement_opt_in_changed_at": None,
        "rank_started_on": date(2010, 8, 16), "has_terminal_degree": False,
        "advancement_application_dates": [], "has_open_annual_review": False, "decision_reviews": [],
        **changes,
    }


def run_save(monkeypatch, row, wants_advancement):
    saved = {**row, "advancement_opt_in": wants_advancement}
    client = AsyncMock()
    client.query.side_effect = [
        QueryResult([], 1), QueryResult([row], 1),
        QueryResult([], 1), QueryResult([saved], 1),
    ]

    async def transaction(callback):
        return await callback(client)

    monkeypatch.setattr(repository, "with_transaction", transaction)
    monkeypatch.setattr(repository, "load_academic_semesters", AsyncMock(return_value=[]))
    return asyncio.run(repository.save_advancement_preference(12, wants_advancement)), client


@pytest.mark.parametrize("wants_advancement", [True, False])
def test_eligible_faculty_can_choose_between_reviews(monkeypatch, wants_advancement):
    result, client = run_save(monkeypatch, faculty_row(), wants_advancement)
    assert result["wantsAdvancement"] is wants_advancement
    assert result["isInReview"] is False
    assert client.query.await_args_list[2].args[1] == [12, wants_advancement]


@pytest.mark.parametrize("wants_advancement", [True, False])
def test_active_review_blocks_changing_either_choice(monkeypatch, wants_advancement):
    with pytest.raises(HttpError) as error:
        run_save(monkeypatch, faculty_row(decision_reviews=[{"review_type": "tenure"}]), wants_advancement)
    assert error.value.status_code == 409
    assert "between reviews" in str(error.value)


@pytest.mark.parametrize("rank", ["Lecturer", "Professor"])
def test_ineligible_rank_cannot_opt_in(monkeypatch, rank):
    with pytest.raises(HttpError) as error:
        run_save(monkeypatch, faculty_row(rank=rank), True)
    assert error.value.status_code == 409


def test_recent_advancement_blocks_opt_in(monkeypatch):
    row = faculty_row(advancement_application_dates=[datetime.now(timezone.utc).date()])
    with pytest.raises(HttpError) as error:
        run_save(monkeypatch, row, True)
    assert error.value.status_code == 409


def test_two_applications_in_four_years_block_a_third(monkeypatch):
    today = datetime.now(timezone.utc).date()
    row = faculty_row(advancement_application_dates=[
        today - timedelta(days=3 * 365), today - timedelta(days=400),
    ])
    with pytest.raises(HttpError) as error:
        run_save(monkeypatch, row, True)
    assert error.value.status_code == 409
    assert "not currently eligible" in str(error.value)


def test_latest_application_counts_once(monkeypatch):
    today = datetime.now(timezone.utc).date()
    row = faculty_row(advancement_application_dates=[today - timedelta(days=400)])
    result, _client = run_save(monkeypatch, row, True)
    assert result["wantsAdvancement"] is True


def test_opted_in_faculty_can_change_their_mind_between_reviews(monkeypatch):
    result, client = run_save(monkeypatch, faculty_row(advancement_opt_in=True), False)
    assert result["wantsAdvancement"] is False
    assert client.query.await_count == 4


def test_same_choice_preserves_the_original_change_timestamp(monkeypatch):
    changed_at = datetime(2026, 9, 29, tzinfo=timezone.utc)
    result, client = run_save(monkeypatch, faculty_row(
        advancement_opt_in=True, advancement_opt_in_changed_at=changed_at,
    ), True)
    assert result["changedAt"] == changed_at.isoformat()
    assert client.query.await_count == 2


@pytest.mark.parametrize("choice", [None, False])
def test_new_advancement_review_requires_explicit_opt_in(choice):
    client = AsyncMock()
    client.query.return_value = QueryResult([faculty_row(advancement_opt_in=choice)], 1)
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.require_advancement_opt_in(client, 12))
    assert error.value.status_code == 409


def test_new_advancement_review_accepts_saved_opt_in():
    client = AsyncMock()
    client.query.return_value = QueryResult([faculty_row(advancement_opt_in=True)], 1)
    asyncio.run(repository.require_advancement_opt_in(client, 12))


@pytest.mark.parametrize("review_type", ["advancement", "advancement_+_tenure", "advancement_+_interim"])
def test_existing_advancement_review_can_continue_without_a_new_opt_in(review_type):
    client = AsyncMock()
    client.query.return_value = QueryResult([{"type": review_type}], 1)
    asyncio.run(repository.require_advancement_opt_in(client, 12, 4))
    assert client.query.await_count == 1


@pytest.mark.parametrize("review_type", ["tenure", "interim"])
def test_adding_advancement_to_a_mandatory_review_requires_opt_in(review_type):
    client = AsyncMock()
    client.query.side_effect = [QueryResult([{"type": review_type}], 1), QueryResult([faculty_row()], 1)]
    with pytest.raises(HttpError) as error:
        asyncio.run(repository.require_advancement_opt_in(client, 12, 4))
    assert error.value.status_code == 409
