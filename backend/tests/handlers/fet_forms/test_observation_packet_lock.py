import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import observation_evidence_handlers as evidence_handlers
from app.handlers.fet_forms import observation_handlers as handlers
from app.lib.fet_forms import packet_lock
from app.request_view import RequestView

DRAFT = {"id": 5, "review_id": 7, "observer_faculty_id": 3, "status": "draft", "source": "form", "form_type": "c1"}
WRITER = {"actor": {"id": 3}, "isAdmin": False}


def closed_with(monkeypatch, reason):
    monkeypatch.setattr(packet_lock, "find_packet_lock_reason", AsyncMock(return_value=reason))
    monkeypatch.setattr(handlers, "find_by_id", AsyncMock(return_value=dict(DRAFT)))
    monkeypatch.setattr(evidence_handlers, "find_by_id", AsyncMock(return_value=dict(DRAFT)))
    monkeypatch.setattr(handlers, "require_observation_writer", AsyncMock(return_value=WRITER))
    monkeypatch.setattr(evidence_handlers, "require_observation_writer", AsyncMock(return_value=WRITER))


def refused(handler, req):
    with pytest.raises(HttpError) as error:
        asyncio.run(handler(req))

    assert error.value.status_code == 409

    return str(error.value)


@pytest.mark.parametrize("reason", ["packet", "ended"])
def test_observation_writes_are_refused_once_the_packet_closes(monkeypatch, reason):
    closed_with(monkeypatch, reason)
    writes = {name: AsyncMock() for name in ("update_draft", "delete_draft", "submit_row", "delete_all_evidence")}

    for name, mock in writes.items():
        monkeypatch.setattr(handlers, name, mock)

    insert_evidence = AsyncMock()
    monkeypatch.setattr(evidence_handlers, "insert_evidence", insert_evidence)
    monkeypatch.setattr(evidence_handlers, "delete_evidence", AsyncMock())
    by_id = RequestView(params={"id": "5"}, body={"formType": "c1"})
    evidence = RequestView(params={"id": "5", "evidenceId": "9"}, body={"criterionIndex": "0"})

    refused(handlers.handle_patch_observation, by_id)
    refused(handlers.handle_delete_observation, by_id)
    refused(handlers.handle_post_observation_file, by_id)
    refused(handlers.handle_post_observation_submit, by_id)
    refused(evidence_handlers.handle_post_observation_evidence, evidence)
    refused(evidence_handlers.handle_delete_observation_evidence, evidence)

    for mock in writes.values():
        mock.assert_not_awaited()

    insert_evidence.assert_not_awaited()


def test_new_observation_is_refused_after_the_review_ends_early(monkeypatch):
    closed_with(monkeypatch, "ended")
    access = {"actor": {"id": 3}, "isAdmin": False, "review": {}, "facReviewId": 21}
    insert_draft = AsyncMock()
    monkeypatch.setattr(handlers, "require_fet_assignment", AsyncMock(return_value=access))
    monkeypatch.setattr(handlers, "insert_draft", insert_draft)

    message = refused(handlers.handle_post_review_observation, RequestView(params={"reviewId": "7"}, body={"formType": "c1"}))

    assert message == "Cannot add a course observation after the review was ended early"
    insert_draft.assert_not_awaited()


def test_observation_edits_still_work_while_the_packet_is_open(monkeypatch):
    closed_with(monkeypatch, None)
    update_draft = AsyncMock(return_value={"row": {**DRAFT, "payload": {}}, "unusedPaths": []})
    monkeypatch.setattr(handlers, "update_draft", update_draft)
    monkeypatch.setattr(handlers, "parse_form_c_payload", lambda body: {"formType": "c1"})
    monkeypatch.setattr(handlers, "apply_draft_write", lambda existing, write: {**write, "docId": None})

    result = asyncio.run(handlers.handle_patch_observation(RequestView(params={"id": "5"}, body={})))

    assert result["status"] == 200
    update_draft.assert_awaited_once()
