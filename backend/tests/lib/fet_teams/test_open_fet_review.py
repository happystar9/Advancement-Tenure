import asyncio
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.repositories.fet_teams import fet_review_repository as repository

ROW = {
    "id": 9, "dossier_id": 4, "review_type": "interim", "target_rank": None, "rank": "Assistant Professor",
    "faculty_id": 140, "has_fet": True, "ended_early_at": None, "fet_forward": False,
    "provost_forward": False, "at_forward": False, "at_changed_at": None, "pres_approve": False, "pres_changed_at": None,
    "bot_approve": False, "bot_changed_at": None,
}


def latest_review(monkeypatch, row):
    monkeypatch.setattr(repository, "query", AsyncMock(return_value=QueryResult([row], 1)))
    monkeypatch.setattr(repository, "load_academic_semesters", AsyncMock(return_value=[]))


def test_an_open_review_blocks_a_new_team(monkeypatch):
    latest_review(monkeypatch, ROW)

    review = asyncio.run(repository.find_open_fet_review(140))

    assert review is not None
    assert review["hasFet"] is True


def test_a_review_ended_early_does_not_block_a_new_team(monkeypatch):
    latest_review(monkeypatch, {**ROW, "ended_early_at": "2026-12-01T12:00:00Z"})

    assert asyncio.run(repository.find_open_fet_review(140)) is None


def test_a_finished_review_does_not_block_a_new_team(monkeypatch):
    latest_review(monkeypatch, {**ROW, "at_forward": True, "pres_approve": True, "pres_changed_at": "2026-11-20"})

    assert asyncio.run(repository.find_open_fet_review(140)) is None


def test_include_closed_still_finds_an_ended_review(monkeypatch):
    latest_review(monkeypatch, {**ROW, "ended_early_at": "2026-12-01T12:00:00Z"})

    review = asyncio.run(repository.find_open_fet_review(140, include_closed=True))

    assert review is not None
    assert review["id"] == 9
