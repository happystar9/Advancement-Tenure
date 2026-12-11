from unittest.mock import AsyncMock

import pytest

from app.handlers.docs import review_folder_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

FOLDER_URL = "https://snow0.sharepoint.com/sites/at/Shared%20Documents/app-files/Sandra%20Foster/Dossiers"


@pytest.fixture
def fakes(monkeypatch):
    access = AsyncMock(return_value=True)
    audit = AsyncMock()
    opened = []

    def item_web_url(path):
        opened.append(path)
        return FOLDER_URL

    monkeypatch.setattr(handler, "has_open_review_access", access)
    monkeypatch.setattr(handler, "dossier_storage_folder", AsyncMock(return_value={
        "faculty_id": 12, "first_name": "Sandra", "last_name": "Foster", "email": "sandra@snow.edu",
    }))
    monkeypatch.setattr(handler, "faculty_storage_folder", AsyncMock(return_value="Sandra Foster 482913"))
    monkeypatch.setattr(handler, "item_web_url", item_web_url)
    monkeypatch.setattr(handler, "record_audit", audit)

    return access, audit, opened


def act_as(monkeypatch, role_name, faculty_id: int | None = 6, is_admin=False):
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {
        "faculty_id": faculty_id, "staff_id": None, "role_name": role_name, "is_admin": is_admin,
    })


def open_folder(review_id="4"):
    return run_handler(handler.handle_open_review_folder(RequestView(params={"reviewId": review_id})))


def test_fet_member_with_open_access_goes_to_the_folder(monkeypatch, fakes):
    access, audit, opened = fakes
    act_as(monkeypatch, "fet_member")

    result = open_folder()

    assert result == {"status": 302, "url": FOLDER_URL}
    access.assert_awaited_once_with(4, 6)
    assert opened == ["Sandra Foster 482913/Dossiers"]
    assert isinstance(handler.faculty_storage_folder, AsyncMock)
    handler.faculty_storage_folder.assert_awaited_once_with(12)
    audit.assert_awaited_once()


def test_admin_skips_the_team_check(monkeypatch, fakes):
    access, _audit, _opened = fakes
    act_as(monkeypatch, "admin", faculty_id=None, is_admin=True)

    assert open_folder()["status"] == 302
    access.assert_not_awaited()


def test_ended_access_is_refused(monkeypatch, fakes):
    access, audit, opened = fakes
    access.return_value = False
    act_as(monkeypatch, "fet_lead")

    result = open_folder()

    assert result["status"] == 403
    assert opened == []
    audit.assert_not_awaited()


@pytest.mark.parametrize("role_name", ["division_dean", "faculty_member", "provost"])
def test_other_roles_are_refused(monkeypatch, fakes, role_name):
    act_as(monkeypatch, role_name)

    assert open_folder()["status"] == 403


def test_missing_folder_is_a_clear_not_found(monkeypatch, fakes):
    act_as(monkeypatch, "fet_member")

    def missing(_path):
        raise OSError("File not found")

    monkeypatch.setattr(handler, "item_web_url", missing)
    result = open_folder()

    assert result["status"] == 404
    assert "not been created" in result["json"]["error"]


def test_bad_review_id_is_rejected(monkeypatch, fakes):
    act_as(monkeypatch, "fet_member")

    assert open_folder("abc")["status"] == 400
