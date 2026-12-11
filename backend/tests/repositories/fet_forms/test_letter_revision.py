import asyncio
from unittest.mock import AsyncMock

from app.db import QueryResult
from app.lib.fet_forms.letter_response import (
    to_letter_responses_payload,
    to_response_dto,
)
from app.lib.fet_forms.recommendation_letter import to_share_dto
from app.repositories.fet_forms import (
    letter_response_repository as letter_response_read,
)
from app.repositories.fet_forms import recommendation_letter_repository as letters
from app.repositories.fet_forms import review_doc_repository as review_docs
from app.repositories.fet_forms.letter_response_repository import (
    RESPONSE_SQL,
    find_own_previous_responses,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    mark_letter_revised,
)


def revise_with(shared_at):
    client = AsyncMock()
    client.query.side_effect = [QueryResult([{"lor_sent_at": shared_at}], 1), QueryResult([], 1), QueryResult([], 1)]
    return asyncio.run(mark_letter_revised(client, 7)), client


def test_replacing_a_shared_letter_marks_it_revised_and_sets_aside_responses():
    is_revised, client = revise_with("2026-09-20T18:00:00Z")
    statements = [call.args[0] for call in client.query.await_args_list]

    assert is_revised is True
    assert "lor_revised_at = NOW()" in statements[1]
    assert "superseded_at = NOW()" in statements[2]
    assert "superseded_at IS NULL" in statements[2]


def test_replacing_a_letter_that_was_never_shared_is_not_a_revision():
    is_revised, client = revise_with(None)

    assert is_revised is False
    assert client.query.await_count == 1


def run_letter_change(monkeypatch, change):
    calls = []

    def record(name):
        async def step(*_args, **_kwargs):
            calls.append(name)
            return [] if name == "released_paths" else None
        return step

    async def transaction(callback):
        return await callback(AsyncMock())

    monkeypatch.setattr(letters, "with_transaction", transaction)
    monkeypatch.setattr(review_docs, "with_transaction", transaction)
    for name in ("replace_review_doc_file", "attach_review_doc", "mark_letter_revised", "clear_letter_marks",
                 "clear_letter_share", "ack_letter_lead"):
        monkeypatch.setattr(letters, name, record(name))
    for name in ("remove_docs", "released_paths"):
        monkeypatch.setattr(review_docs, name, record(name))
    monkeypatch.setattr(letters, "find_by_review_id", AsyncMock(return_value={"doc_id": 3, "file_path": "a.pdf"}))
    asyncio.run(change())
    return calls


def test_replacing_the_letter_checks_for_a_revision_before_clearing_the_share(monkeypatch):
    calls = run_letter_change(monkeypatch, lambda: letters.save_letter(7, 3, 1, {"doc_id": 3}, "Letter", "b.pdf"))

    assert calls.index("mark_letter_revised") < calls.index("clear_letter_share")


def test_first_upload_is_not_a_revision(monkeypatch):
    calls = run_letter_change(monkeypatch, lambda: letters.save_letter(7, 3, 1, None, "Letter", "a.pdf"))

    assert "mark_letter_revised" not in calls


def test_deleting_a_shared_letter_also_counts_as_a_revision(monkeypatch):
    calls = run_letter_change(monkeypatch, lambda: letters.delete_letter(7))

    assert calls.index("mark_letter_revised") < calls.index("clear_letter_share")


def test_current_responses_skip_set_aside_ones():
    assert "resp.superseded_at IS NULL" in RESPONSE_SQL


def test_previous_responses_are_only_the_viewers_own_set_aside_ones(monkeypatch):
    run = AsyncMock(return_value=QueryResult([{"id": 5}], 1))
    monkeypatch.setattr(letter_response_read, "query", run)
    monkeypatch.setattr(letter_response_read, "find_attachments", AsyncMock(return_value=[{"doc_id": 9}]))

    rows = asyncio.run(find_own_previous_responses(7, 12))
    call = run.await_args
    assert call is not None
    sql, params = call.args

    assert rows == [{"id": 5, "attachments": [{"doc_id": 9}]}]
    assert params == [7, 12]
    assert "resp.superseded_at IS NOT NULL" in sql
    assert "resp.created_by_faculty_id = $2" in sql
    assert "dr.doc_id IS NULL" in sql


def test_payloads_carry_the_revision_date_and_previous_responses():
    review = {"id": 7, "candidateId": 12, "lorRevisedAt": "2026-10-01T18:00:00Z"}
    old = to_response_dto({"id": 5, "created_by_faculty_id": 12, "superseded_at": "2026-10-01T18:00:00Z"}, review)
    payload = to_letter_responses_payload(
        review=review, viewer_kind="candidate", can_write=True, responses=[], mine=None, previous=[old],
    )

    assert payload["revisedAt"] == "2026-10-01T18:00:00.000Z"
    assert payload["previous"][0]["supersededAt"] == "2026-10-01T18:00:00.000Z"
    assert to_share_dto({"lor_revised_at": "2026-10-01T18:00:00Z"})["revisedAt"] == "2026-10-01T18:00:00.000Z"
