import asyncio
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.handlers.dossiers.dossier_handlers import aa_fields
from app.repositories.dossiers import dossier_aa_repository, dossier_lookup
from app.repositories.dossiers.return_notes_sql import return_notes_sql
from app.repositories.table.review_repository import REVIEW_SQL

NOTES = [
    {"note": "Add your plan.", "sentAt": "2026-09-05T16:00:00+00:00", "sentBy": "Barbara Chapman"},
    {"note": "Update your CV.", "sentAt": "2026-08-28T15:30:00+00:00", "sentBy": "Barbara Chapman"},
]

DOSSIER_ROW = {
    "id": 4,
    "submitted_at": None,
    "needs_cycle_choice": False,
    "aa_status": "returned",
    "aa_decided_at": None,
    "aa_return_note": "Add your plan.",
    "due_extended_to": None,
}


def test_return_notes_sql_lists_one_dossiers_notes_newest_first():
    sql = return_notes_sql("d")

    assert "FROM dossier_return_note rn" in sql
    assert "rn.dossier_id = d.id" in sql
    assert "ORDER BY rn.created_at DESC" in sql
    assert "'[]'::json" in sql


def test_review_rows_include_the_return_notes():
    assert "AS aa_return_notes" in REVIEW_SQL


def test_returning_a_dossier_also_saves_the_note(monkeypatch):
    query = AsyncMock(return_value=QueryResult([{"id": 4}], 1))
    monkeypatch.setattr(dossier_aa_repository, "query", query)

    is_saved = asyncio.run(
        dossier_aa_repository.record_aa_decision(4, "pending", "returned", 7, note="Add your plan."),
    )

    sql, params = query.await_args_list[0].args
    assert is_saved is True
    assert "INSERT INTO dossier_return_note" in sql
    assert "WHERE $3::varchar = 'returned'" in sql
    assert params == [4, "pending", "returned", 7, "Add your plan.", None]


def test_a_stale_status_saves_nothing(monkeypatch):
    query = AsyncMock(return_value=QueryResult([], 0))
    monkeypatch.setattr(dossier_aa_repository, "query", query)

    is_saved = asyncio.run(dossier_aa_repository.record_aa_decision(4, "pending", "approved", 7))

    assert is_saved is False


def test_latest_dossier_carries_every_return_note(monkeypatch):
    query = AsyncMock(return_value=QueryResult([{**DOSSIER_ROW, "aa_return_notes": NOTES}], 1))
    monkeypatch.setattr(dossier_lookup, "query", query)

    dossier = asyncio.run(dossier_lookup.find_latest_dossier(12))

    assert dossier is not None
    assert dossier["aaReturnNotes"] == NOTES
    assert "AS aa_return_notes" in query.await_args_list[0].args[0]


def test_latest_dossier_without_notes_has_an_empty_list(monkeypatch):
    query = AsyncMock(return_value=QueryResult([{**DOSSIER_ROW, "aa_return_notes": None}], 1))
    monkeypatch.setattr(dossier_lookup, "query", query)

    dossier = asyncio.run(dossier_lookup.find_latest_dossier(12))

    assert dossier is not None
    assert dossier["aaReturnNotes"] == []


def test_dossier_response_keeps_notes_after_the_faculty_member_resubmits():
    dossier = {"aaStatus": "pending", "aaReturnNote": "Add your plan.", "aaReturnNotes": NOTES}

    fields = aa_fields(dossier, {"type": "advancement"})

    assert fields["aaReturnNotes"] == NOTES
    assert fields["aaReturnNote"] is None


def test_dossier_response_without_a_dossier_has_no_notes():
    fields = aa_fields(None, None)

    assert fields["aaReturnNotes"] == []
