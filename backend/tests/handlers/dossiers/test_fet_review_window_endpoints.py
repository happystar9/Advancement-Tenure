from datetime import date
from unittest.mock import AsyncMock

from app.handlers.dossiers import dossier_handlers as courses_handler
from app.handlers.dossiers import past_dossier_handlers as past_handler
from app.request_view import RequestView
from tests.handler_result import run_handler

REVIEWS = [
    {"id": 4, "type": "tenure", "date_started": date(2026, 9, 1)},
    {"id": 1, "type": "interim", "date_started": date(2022, 9, 1)},
]


def request(**params):
    return RequestView(params={"facultyId": "12", **params}, query={}, body={})


def test_fet_members_only_get_courses_since_the_last_a_and_t_review(monkeypatch):
    find = AsyncMock(return_value=[])
    monkeypatch.setattr(courses_handler, "require_review_access", AsyncMock(return_value=None))
    monkeypatch.setattr(courses_handler, "is_acting_as_fet", lambda req: True)
    monkeypatch.setattr(courses_handler, "find_faculty_reviews", AsyncMock(return_value=REVIEWS))
    monkeypatch.setattr(courses_handler, "find_faculty_courses", find)

    run_handler(courses_handler.handle_get_dossier_courses(request()))

    find.assert_awaited_once_with(12, date(2022, 9, 1))


def test_fet_members_cannot_list_past_dossiers(monkeypatch):
    find = AsyncMock(return_value=[])
    monkeypatch.setattr(past_handler, "require_review_access", AsyncMock(return_value=None))
    monkeypatch.setattr(past_handler, "is_acting_as_fet", lambda req: True)
    monkeypatch.setattr(past_handler, "find_past_dossiers", find)

    result = run_handler(past_handler.handle_get_past_dossiers(request()))

    assert result["status"] == 403
    find.assert_not_called()


def test_fet_members_cannot_open_a_past_dossier(monkeypatch):
    monkeypatch.setattr(past_handler, "require_review_access", AsyncMock(return_value=None))
    monkeypatch.setattr(past_handler, "is_acting_as_fet", lambda req: True)

    result = run_handler(past_handler.handle_get_past_dossier(request(dossierId="3")))

    assert result["status"] == 403
