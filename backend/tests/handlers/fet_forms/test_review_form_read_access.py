import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import comprehensive_review_handlers as comprehensive
from app.handlers.fet_forms import fet_workflow_handlers as workflow
from app.handlers.fet_forms import observation_handlers as observations
from app.handlers.fet_forms import post_packet as packet
from app.handlers.fet_forms import recommendation_letter_handlers as letter
from app.lib.fet_forms import review_form_access as access
from app.request_view import RequestView

REVIEW = {"id": 7, "candidateId": 42}


def request():
    return RequestView(params={"reviewId": "7"}, query={}, body={})


def stub_letter(monkeypatch):
    monkeypatch.setattr(letter, "load_letter_payload", AsyncMock(return_value={"letter": None}))

    return letter.handle_get_recommendation_letter


def stub_comprehensive(monkeypatch):
    monkeypatch.setattr(comprehensive, "load_comprehensive_payload", AsyncMock(return_value={"status": "draft"}))

    return comprehensive.handle_get_comprehensive_review


def stub_observations(monkeypatch):
    monkeypatch.setattr(observations, "find_by_review_id", AsyncMock(return_value=[]))
    monkeypatch.setattr(observations, "review_form_permissions", AsyncMock(return_value={"canWriteObservation": False}))

    return observations.handle_get_review_observations


def stub_workflow(monkeypatch):
    monkeypatch.setattr(workflow, "acting_from_request", lambda _req: {"faculty_id": 3})
    monkeypatch.setattr(workflow, "load_fet_workflow", AsyncMock(return_value={"steps": []}))

    return workflow.handle_get_fet_workflow


def stub_packet(monkeypatch):
    monkeypatch.setattr(packet, "packet_state", AsyncMock(return_value={"isSubmitted": False}))

    return packet.handle_get_packet


READ_HANDLERS = [
    (letter, stub_letter),
    (comprehensive, stub_comprehensive),
    (observations, stub_observations),
    (workflow, stub_workflow),
    (packet, stub_packet),
]


@pytest.mark.parametrize(("module", "stub"), READ_HANDLERS)
def test_reader_with_dossier_access_gets_the_form(monkeypatch, module, stub):
    handler = stub(monkeypatch)
    reader = AsyncMock(return_value=REVIEW)
    monkeypatch.setattr(module, "require_review_reader", reader)

    result = asyncio.run(handler(request()))

    assert result["status"] == 200
    reader.assert_awaited_once()
    assert reader.await_args_list[0].args[1] == 7


@pytest.mark.parametrize(("module", "stub"), READ_HANDLERS)
def test_reader_without_dossier_access_is_refused(monkeypatch, module, stub):
    handler = stub(monkeypatch)
    monkeypatch.setattr(module, "require_review_reader", AsyncMock(side_effect=HttpError(403, "no")))

    with pytest.raises(HttpError) as failure:
        asyncio.run(handler(request()))

    assert failure.value.status_code == 403


def test_review_reader_checks_the_candidates_dossier_access(monkeypatch):
    monkeypatch.setattr(access, "find_review_form_context", AsyncMock(return_value=REVIEW))
    dossier_check = AsyncMock()
    monkeypatch.setattr(access, "require_review_access", dossier_check)
    req = request()

    review = asyncio.run(access.require_review_reader(req, 7))

    assert review == REVIEW
    dossier_check.assert_awaited_once_with(req, 42, 7)


def test_review_reader_refuses_when_the_dossier_check_refuses(monkeypatch):
    monkeypatch.setattr(access, "find_review_form_context", AsyncMock(return_value=REVIEW))
    monkeypatch.setattr(access, "require_review_access", AsyncMock(side_effect=HttpError(403, "Your review access has ended")))

    with pytest.raises(HttpError) as failure:
        asyncio.run(access.require_review_reader(request(), 7))

    assert failure.value.status_code == 403


def test_review_reader_reports_a_missing_review(monkeypatch):
    monkeypatch.setattr(access, "find_review_form_context", AsyncMock(return_value=None))
    dossier_check = AsyncMock()
    monkeypatch.setattr(access, "require_review_access", dossier_check)

    with pytest.raises(HttpError) as failure:
        asyncio.run(access.require_review_reader(request(), 7))

    assert failure.value.status_code == 404
    dossier_check.assert_not_awaited()
