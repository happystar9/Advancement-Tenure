from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_teams import fet_team_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

TEAM = {"reviewId": 7, "facultyId": "12", "faculty": "Riley Bradshaw", "division": "Science", "reviewType": "advancement"}
BODY = {"leadId": 21, "memberIds": [22, 23], "dueDate": "2026-12-01"}


def request(review_id="7", body=BODY):
    return RequestView(params={"reviewId": review_id}, body=body)


@pytest.fixture
def editor(monkeypatch):
    monkeypatch.setattr(
        handler,
        "acting_from_request",
        lambda req: {"faculty_id": None, "staff_id": 3, "role_name": "admin"},
    )
    mocks = SimpleNamespace(
        require_team_editor=AsyncMock(return_value={"isGlobal": True, "isStaff": True}),
        find_fet_team_by_review_id=AsyncMock(return_value=TEAM),
        require_candidate=AsyncMock(return_value={"id": 12, "division": "Science"}),
        require_members=AsyncMock(return_value={"lead": {"id": 21}, "members": [{"id": 22}, {"id": 23}]}),
        save_fet_team=AsyncMock(),
        record_audit=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        monkeypatch.setattr(handler, name, mock)

    monkeypatch.setattr(handler, "validate_fet_assignment", lambda **kwargs: None)

    return mocks


def test_team_with_packet_sent_to_at_cannot_be_edited(editor):
    editor.find_fet_team_by_review_id.return_value = {**TEAM, "isFetForward": True}

    result = run_handler(handler.handle_patch_fet_team(request()))

    assert result["status"] == 409
    editor.save_fet_team.assert_not_awaited()
    editor.record_audit.assert_not_awaited()


def test_team_before_packet_is_sent_is_saved(editor):
    editor.find_fet_team_by_review_id.return_value = {**TEAM, "isFetForward": False}

    result = run_handler(handler.handle_patch_fet_team(request()))

    assert result["status"] == 200
    editor.save_fet_team.assert_awaited_once()
    editor.record_audit.assert_awaited_once()


def test_admin_edit_saves_the_new_review_type(editor):
    result = run_handler(handler.handle_patch_fet_team(request(body={**BODY, "reviewType": "tenure"})))

    assert result["status"] == 200
    saved = editor.save_fet_team.await_args.kwargs
    assert saved["review_type"] == "tenure"
    assert saved["is_type_change"] is True


def test_dean_edit_keeps_the_review_type(editor):
    editor.require_team_editor.return_value = {"division": "Science", "roleName": "division_dean"}

    result = run_handler(handler.handle_patch_fet_team(request(body={**BODY, "reviewType": "tenure"})))

    assert result["status"] == 200
    saved = editor.save_fet_team.await_args.kwargs
    assert saved["review_type"] == "advancement"
    assert saved["is_type_change"] is False


def test_review_ended_early_cannot_change_type(editor):
    editor.find_fet_team_by_review_id.return_value = {**TEAM, "endedEarlyAt": "2026-10-01T00:00:00Z"}

    result = run_handler(handler.handle_patch_fet_team(request(body={**BODY, "reviewType": "tenure"})))

    assert result["status"] == 409
    editor.save_fet_team.assert_not_awaited()
