import asyncio
from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_teams import fet_team_handlers as handler
from app.request_view import RequestView

VIEWER_ID = 30


def team(review_id, roster_ids, department="Biology", is_aa_cleared=True):
    return {
        "id": str(review_id), "department": department, "isAaCleared": is_aa_cleared,
        "roster": [{"id": str(member_id)} for member_id in roster_ids],
        "endedEarlyAt": None, "endedEarlyReason": None,
    }


ON_TEAM = team(1, [VIEWER_ID, 31])
NOT_ON_TEAM = team(2, [40, 41], department="History")
NOT_CLEARED = team(3, [VIEWER_ID], is_aa_cleared=False)
ALL_TEAMS = [ON_TEAM, NOT_ON_TEAM, NOT_CLEARED]


@pytest.fixture
def load(monkeypatch):
    def as_viewer(role_name, office=None, faculty_id=VIEWER_ID):
        monkeypatch.setattr(
            handler, "acting_from_request",
            lambda req: {"faculty_id": faculty_id, "staff_id": None, "role_name": role_name},
        )
        monkeypatch.setattr(handler, "find_faculty_by_id", AsyncMock(return_value={
            "id": VIEWER_ID, "firstName": "Pat", "lastName": "Lee",
            "division": "Science", "department": "Biology", "officeName": office,
        }))
        find = AsyncMock(return_value=ALL_TEAMS)
        monkeypatch.setattr(handler, "find_fet_teams", find)
        result = asyncio.run(handler.handle_get_fet_teams(RequestView()))

        return [item["id"] for item in result["json"]["teams"]], find

    return as_viewer


def test_a_faculty_member_only_gets_teams_they_serve_on(load):
    ids, _ = load("faculty_member")

    assert ids == ["1", "3"]


@pytest.mark.parametrize("role_name", ["fet_lead", "fet_member"])
def test_fet_members_only_get_their_cleared_teams(load, role_name):
    ids, _ = load(role_name)

    assert ids == ["1"]


def test_a_chair_gets_their_department(load):
    ids, _ = load("department_chair", office="department_chair")

    assert ids == ["1", "3"]


def test_a_chair_role_without_the_office_only_gets_own_teams(load):
    ids, _ = load("department_chair", office=None)

    assert ids == ["1", "3"]
    assert "2" not in ids


def test_a_dean_gets_their_division(load):
    ids, find = load("division_dean", office="division_dean")

    find.assert_awaited_once_with("Science")
    assert ids == ["1", "2", "3"]


def test_a_dean_role_without_the_office_only_gets_own_teams(load):
    ids, find = load("division_dean", office=None)

    find.assert_awaited_once_with(None)
    assert ids == ["1", "3"]


def test_admin_gets_every_team(load):
    ids, find = load("admin", faculty_id=None)

    find.assert_awaited_once_with(None)
    assert ids == ["1", "2", "3"]
