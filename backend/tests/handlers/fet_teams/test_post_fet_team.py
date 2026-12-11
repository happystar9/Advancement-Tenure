from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_teams import fet_team_handlers as handler
from app.lib.fet_teams import team_review_choice as choice
from app.request_view import RequestView
from tests.handler_result import run_handler

DEAN = {"id": 5, "division": "Science", "roleName": "division_dean"}
ADMIN = {"isGlobal": True, "isStaff": True}
OPEN_REVIEW = {"id": 40, "facultyId": 12, "reviewType": "advancement", "hasFet": False, "isForwarded": False}
OTHER_DIVISION_REVIEW_ID = 99
BODY = {"facultyId": 12, "reviewType": "advancement", "leadId": 21, "memberIds": [22, 23], "dueDate": "2026-12-01"}


def request(**changes):
    return RequestView(params={}, body={**BODY, **changes})


@pytest.fixture
def creator(monkeypatch):
    monkeypatch.setattr(
        handler,
        "acting_from_request",
        lambda req: {"faculty_id": 5, "staff_id": None, "role_name": "division_dean"},
    )
    mocks = SimpleNamespace(
        require_team_editor=AsyncMock(return_value=DEAN),
        require_candidate=AsyncMock(return_value={"id": 12, "division": "Science"}),
        require_members=AsyncMock(return_value={"lead": {"id": 21}, "members": [{"id": 22}, {"id": 23}]}),
        ensure_current_dossier=AsyncMock(),
        save_fet_team=AsyncMock(return_value=40),
        find_fet_team_by_review_id=AsyncMock(return_value={"reviewId": 40}),
        record_audit=AsyncMock(),
        notify_team_saved=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        monkeypatch.setattr(handler, name, mock)

    monkeypatch.setattr(handler, "validate_fet_assignment", lambda **kwargs: None)
    mocks.find_open_fet_review = AsyncMock(return_value=OPEN_REVIEW)
    monkeypatch.setattr(choice, "find_open_fet_review", mocks.find_open_fet_review)

    return mocks


def assert_rejected(result, creator):
    assert result["status"] == 409
    creator.save_fet_team.assert_not_awaited()
    creator.record_audit.assert_not_awaited()


def test_review_from_another_division_is_rejected(creator):
    result = run_handler(handler.handle_post_fet_team(request(reviewId=OTHER_DIVISION_REVIEW_ID)))

    assert_rejected(result, creator)


def test_forwarded_review_is_rejected(creator):
    creator.find_open_fet_review.return_value = {**OPEN_REVIEW, "isForwarded": True}

    result = run_handler(handler.handle_post_fet_team(request(reviewId=40)))

    assert_rejected(result, creator)


def test_review_of_a_different_candidate_is_rejected(creator):
    result = run_handler(handler.handle_post_fet_team(request(reviewId=41)))

    assert_rejected(result, creator)


def test_admin_review_must_belong_to_the_candidate(creator):
    creator.require_team_editor.return_value = ADMIN

    result = run_handler(handler.handle_post_fet_team(request(reviewId=41)))

    assert_rejected(result, creator)


def test_valid_create_joins_the_open_review(creator):
    result = run_handler(handler.handle_post_fet_team(request(reviewId=40)))

    assert result["status"] == 201
    assert creator.save_fet_team.await_args.kwargs["review_id"] == 40


def test_create_without_a_review_id_finds_the_open_review(creator):
    result = run_handler(handler.handle_post_fet_team(request()))

    assert result["status"] == 201
    assert creator.save_fet_team.await_args.kwargs["review_id"] == 40


def test_create_with_no_open_review_starts_a_new_one(creator):
    creator.find_open_fet_review.return_value = None

    result = run_handler(handler.handle_post_fet_team(request()))

    assert result["status"] == 201
    assert creator.save_fet_team.await_args.kwargs["review_id"] is None
