import asyncio
from datetime import date
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.repositories.fet_forms import review_form_repository as repository

SEMESTERS = [
    {"academic_year": 2026, "term": "fall", "starts_on": date(2026, 8, 17)},
    {"academic_year": 2026, "term": "spring", "starts_on": date(2027, 1, 11)},
]
ROW = {
    "id": 7,
    "date_started": date(2026, 8, 20),
    "date_due": date(2027, 4, 30),
    "due_extended_to": None,
    "review_type": "advancement",
    "target_rank": None,
    "candidate_rank": "assistant_professor",
    "dossier_id": 3,
    "aa_status": "approved",
    "candidate_id": 11,
    "candidate_department": "Biology",
    "candidate_division": "Science",
    "candidate_name": "Jane Doe",
    "lor_sent_at": "2027-01-15T00:00:00.000Z",
    "lor_sent_candidate": True,
    "lor_sent_chair": True,
    "lor_sent_dean": True,
    "chair_id": 21,
    "chair_name": "Chair Person",
    "dean_id": 31,
    "dean_name": "Dean Person",
}


def load_context(monkeypatch):
    run = AsyncMock(return_value=QueryResult([ROW], 1))
    monkeypatch.setattr(repository, "query", run)

    return asyncio.run(repository.find_review_form_context(7)), run


def test_the_context_selects_the_packet_due_date(monkeypatch):
    context, run = load_context(monkeypatch)

    assert run.await_args is not None
    assert context is not None
    assert "rv.date_due" in run.await_args.args[0]
    assert context["dateDue"] == date(2027, 4, 30)
    assert "d.aa_status" in run.await_args.args[0]
    assert context["aaStatus"] == "approved"


def test_the_context_response_due_is_the_week_ten_friday_not_fourteen_days_after_sharing(monkeypatch):
    context, _ = load_context(monkeypatch)

    assert review_deadlines(context, SEMESTERS)["responseDue"] == "2027-03-19"
