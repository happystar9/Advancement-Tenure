from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_teams import fet_team_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

TEAM = {"reviewId": 7, "facultyId": "12", "faculty": "Riley Bradshaw", "division": "Science"}


def request(review_id="7"):
    return RequestView(params={"reviewId": review_id})


@pytest.fixture
def editor(monkeypatch):
    monkeypatch.setattr(
        handler,
        "acting_from_request",
        lambda req: {"faculty_id": None, "staff_id": 3, "role_name": "admin"},
    )
    mocks = SimpleNamespace(
        require_team_editor=AsyncMock(return_value={"isGlobal": True}),
        find_fet_team_by_review_id=AsyncMock(return_value=TEAM),
        delete_fet_team=AsyncMock(),
        record_audit=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        monkeypatch.setattr(handler, name, mock)

    return mocks


def test_invalid_review_id_is_rejected(editor):
    result = run_handler(handler.handle_delete_fet_team(request("abc")))

    assert result["status"] == 400
    editor.delete_fet_team.assert_not_awaited()


def test_missing_team_is_not_found(editor):
    editor.find_fet_team_by_review_id.return_value = None

    result = run_handler(handler.handle_delete_fet_team(request()))

    assert result["status"] == 404
    editor.delete_fet_team.assert_not_awaited()


@pytest.mark.parametrize("flag", ["hasLetter", "isFetForward"])
def test_team_with_letter_or_forwarded_packet_is_kept(editor, flag):
    editor.find_fet_team_by_review_id.return_value = {**TEAM, flag: True}

    result = run_handler(handler.handle_delete_fet_team(request()))

    assert result["status"] == 409
    editor.delete_fet_team.assert_not_awaited()


def test_team_is_deleted_and_audited(editor):
    result = run_handler(handler.handle_delete_fet_team(request()))

    assert result == {"status": 200, "json": {"reviewId": 7}}
    editor.delete_fet_team.assert_awaited_once_with(7)
    assert editor.record_audit.await_args.args[1]["action"] == "remove"


def test_dean_only_finds_teams_in_their_division(editor):
    editor.require_team_editor.return_value = {"division": "Arts"}

    run_handler(handler.handle_delete_fet_team(request()))

    editor.find_fet_team_by_review_id.assert_awaited_once_with(7, "Arts")
