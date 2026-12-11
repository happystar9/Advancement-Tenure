import asyncio
from unittest.mock import AsyncMock

from app.lib.dossiers import action_plan as editor

CHAIR = {"id": 1, "officeName": "department_chair", "department": "Biology", "division": "STEM"}
DEAN = {"id": 2, "officeName": "division_dean", "department": "Math", "division": "STEM"}
BIOLOGY_FACULTY = {"id": 7, "department": "Biology", "division": "STEM"}
HISTORY_FACULTY = {"id": 8, "department": "History", "division": "Humanities"}


def test_chair_may_add_an_action_plan_for_their_department():
    assert editor.is_action_plan_office("department_chair", CHAIR, BIOLOGY_FACULTY) is True


def test_chair_may_not_add_an_action_plan_outside_their_department():
    assert editor.is_action_plan_office("department_chair", CHAIR, HISTORY_FACULTY) is False


def test_dean_may_add_an_action_plan_for_their_division():
    assert editor.is_action_plan_office("division_dean", DEAN, BIOLOGY_FACULTY) is True
    assert editor.is_action_plan_office("division_dean", DEAN, HISTORY_FACULTY) is False


def test_acting_role_must_match_the_held_office():
    assert editor.is_action_plan_office("division_dean", CHAIR, BIOLOGY_FACULTY) is False
    assert editor.is_action_plan_office("faculty_member", CHAIR, BIOLOGY_FACULTY) is False


def test_office_holder_does_not_use_this_path_for_their_own_dossier():
    assert editor.is_action_plan_office("department_chair", CHAIR, {**CHAIR}) is False


def stub_people(monkeypatch, people):
    async def find(person_id):
        return people.get(int(person_id))

    monkeypatch.setattr(editor, "find_person_by_id", AsyncMock(side_effect=find))


def test_only_the_action_plan_category_is_opened_to_the_chair(monkeypatch):
    stub_people(monkeypatch, {1: CHAIR, 7: BIOLOGY_FACULTY})
    acting = {"role_name": "department_chair", "faculty_id": 1}

    assert asyncio.run(editor.can_add_action_plan(acting, 7, editor.ACTION_PLAN_LABEL)) is True
    assert asyncio.run(editor.can_add_action_plan(acting, 7, "Syllabi")) is False
