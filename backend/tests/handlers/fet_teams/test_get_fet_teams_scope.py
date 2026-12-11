from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_teams import fet_team_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

CHAIR = {"id": 93, "firstName": "Jane", "lastName": "Naylor", "officeName": "department_chair", "department": "Biology"}


def team(review_id, department, roster_ids, is_cleared=True):
    return {
        "reviewId": review_id,
        "department": department,
        "isAaCleared": is_cleared,
        "roster": [{"id": str(person_id)} for person_id in roster_ids],
    }


TEAMS = [
    team(1, "Biology", [5]),
    team(2, "History", [93, 5]),
    team(3, "Music", [93], is_cleared=False),
]


@pytest.fixture
def acting_chair(monkeypatch):
    monkeypatch.setattr(
        handler,
        "acting_from_request",
        lambda req: {"faculty_id": 93, "staff_id": None, "role_name": "department_chair"},
    )
    monkeypatch.setattr(handler, "find_faculty_by_id", AsyncMock(return_value=CHAIR))
    monkeypatch.setattr(handler, "find_fet_teams", AsyncMock(return_value=TEAMS))


def review_ids(result):
    return [item["reviewId"] for item in result["json"]["teams"]]


def test_chair_list_stays_scoped_to_their_department(acting_chair):
    result = run_handler(handler.handle_get_fet_teams(RequestView(query={})))

    assert review_ids(result) == [1]


def test_mine_scope_returns_every_cleared_team_they_serve_on(acting_chair):
    result = run_handler(handler.handle_get_fet_teams(RequestView(query={"scope": "mine"})))

    assert review_ids(result) == [2]
    assert result["json"]["viewer"]["name"] == "Jane Naylor"


def test_mine_scope_asks_the_database_for_only_their_teams(acting_chair, monkeypatch):
    find = AsyncMock(return_value=TEAMS)
    monkeypatch.setattr(handler, "find_fet_teams", find)

    run_handler(handler.handle_get_fet_teams(RequestView(query={"scope": "mine"})))

    find.assert_awaited_once_with(None, member_id=93)


ADMIN = {"allowedRoles": ["admin", "faculty_member"]}
CHAIR_ONLY = {"allowedRoles": ["department_chair", "faculty_member"]}


def test_all_scope_gives_an_admin_every_team_while_masquerading(acting_chair):
    result = run_handler(handler.handle_get_fet_teams(RequestView(query={"scope": "all"}, identity=ADMIN)))

    assert review_ids(result) == [1, 2, 3]


def test_all_scope_is_refused_without_an_admin_session(acting_chair):
    result = run_handler(handler.handle_get_fet_teams(RequestView(query={"scope": "all"}, identity=CHAIR_ONLY)))

    assert result["status"] == 403
