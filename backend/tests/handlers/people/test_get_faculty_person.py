from unittest.mock import AsyncMock

from app.errors import HttpError
from app.handlers.people import people_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

PERSON = {"id": 12, "firstName": "Ada", "lastName": "Lovelace", "tenureStatus": "tenure_track"}


def request(faculty_id="12"):
    return RequestView(params={"facultyId": faculty_id}, query={}, body={})


def stub(monkeypatch, *, refused=None):
    access = AsyncMock(side_effect=refused)
    find = AsyncMock(return_value=PERSON)

    monkeypatch.setattr(handler, "require_review_access", access)
    monkeypatch.setattr(handler, "find_faculty_by_id", find)
    monkeypatch.setattr(handler, "load_academic_semesters", AsyncMock(return_value=[]))
    monkeypatch.setattr(handler, "scheduled_dossier_due", lambda _person, _semesters: None)
    monkeypatch.setattr(handler, "tenure_clock_summary", lambda _person, _semesters: None)

    return access, find


def test_checks_access_for_the_requested_faculty(monkeypatch):
    access, find = stub(monkeypatch)

    result = run_handler(handler.handle_get_faculty_person(request()))

    assert result["status"] == 200
    assert result["json"]["person"]["tenureStatus"] == "tenure_track"
    assert access.await_args is not None
    assert access.await_args.args[1] == 12
    find.assert_awaited_once_with(12)


def test_refused_access_reads_no_personnel_data(monkeypatch):
    _access, find = stub(monkeypatch, refused=HttpError(403, "You do not have access to this dossier"))

    result = run_handler(handler.handle_get_faculty_person(request()))

    assert result["status"] == 403
    find.assert_not_called()


def test_rejects_a_bad_faculty_id_before_checking_access(monkeypatch):
    access, find = stub(monkeypatch)

    result = run_handler(handler.handle_get_faculty_person(request("abc")))

    assert result["status"] == 400
    access.assert_not_called()
    find.assert_not_called()
