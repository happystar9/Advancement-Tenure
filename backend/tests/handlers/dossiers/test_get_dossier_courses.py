from unittest.mock import AsyncMock

from app.errors import HttpError
from app.handlers.dossiers import dossier_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

COURSE = {"id": "202540-40123", "code": "BIOL 1010-001"}


def request(faculty_id="12"):
    return RequestView(params={"facultyId": faculty_id}, query={}, body={})


def stub(monkeypatch, *, refused=None, courses=None):
    find = AsyncMock(return_value=courses or [])

    monkeypatch.setattr(handler, "require_review_access", AsyncMock(side_effect=refused))
    monkeypatch.setattr(handler, "find_faculty_courses", find)

    return find


def test_returns_courses_from_our_database(monkeypatch):
    find = stub(monkeypatch, courses=[COURSE])

    result = run_handler(handler.handle_get_dossier_courses(request()))

    assert result["status"] == 200
    assert result["json"] == {"facultyId": 12, "courses": [COURSE]}
    find.assert_awaited_once_with(12)


def test_never_reads_banner(monkeypatch):
    stub(monkeypatch)

    assert not hasattr(handler, "fetch_banner_courses")


def test_refused_access_reads_no_courses(monkeypatch):
    find = stub(monkeypatch, refused=HttpError(403, "No access"))

    result = run_handler(handler.handle_get_dossier_courses(request()))

    assert result["status"] == 403
    find.assert_not_called()


def test_rejects_a_bad_faculty_id(monkeypatch):
    find = stub(monkeypatch)

    result = run_handler(handler.handle_get_dossier_courses(request("abc")))

    assert result["status"] == 400
    find.assert_not_called()
