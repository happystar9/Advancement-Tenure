from unittest.mock import AsyncMock

import pytest

from app.handlers.docs import review_folder_handlers as handler
from app.lib.auth import acting
from app.request_view import RequestView
from tests.handler_result import run_handler

FOLDER = "Sandra Foster/Reviews/FET Tenure 2026"
FOLDER_URL = "https://snow0.sharepoint.com/sites/at/Shared%20Documents/app-files/Sandra%20Foster/Reviews/FET%20Tenure%202026"


@pytest.fixture
def fakes(monkeypatch):
    share = AsyncMock(return_value=FOLDER)
    audit = AsyncMock()
    sent = AsyncMock(return_value=True)

    monkeypatch.setattr(handler, "share_review_folder", share)
    monkeypatch.setattr(handler, "_is_sent_to", sent)
    monkeypatch.setattr(handler, "item_web_url", lambda _folder: FOLDER_URL)
    monkeypatch.setattr(handler, "find_review_form_context", AsyncMock(return_value={"candidateName": "Sandra Foster"}))
    monkeypatch.setattr(handler, "record_audit", audit)
    monkeypatch.setattr(handler, "refresh_review_pdfs", AsyncMock())
    monkeypatch.setattr(handler, "copy_dossier_quietly", AsyncMock())

    return share, audit, sent


def act_as(monkeypatch, role_name):
    def acting_for(_req):
        return {"faculty_id": None, "staff_id": 3, "role_name": role_name, "is_admin": role_name == "admin"}

    monkeypatch.setattr(acting, "acting_from_request", acting_for)
    monkeypatch.setattr(handler, "acting_from_request", acting_for)
    monkeypatch.setattr(acting, "find_staff_by_id", AsyncMock(return_value={
        "id": 3, "roleName": role_name, "roleNames": [role_name], "email": f"{role_name}@college.edu",
    }))


def open_folder(review_id="4"):
    return run_handler(handler.handle_open_review_files_folder(RequestView(params={"reviewId": review_id})))


@pytest.mark.parametrize("role_name", ["admin", "provost", "president"])
def test_admin_provost_and_president_are_shared_the_folder(monkeypatch, fakes, role_name):
    share, audit, sent = fakes
    act_as(monkeypatch, role_name)

    result = open_folder()

    assert result == {"status": 302, "url": FOLDER_URL}
    sent.assert_awaited_once_with(4, role_name)
    share.assert_awaited_once_with(4, [f"{role_name}@college.edu"])
    audit.assert_awaited_once()


@pytest.mark.parametrize("role_name", ["atc", "fet_lead", "division_dean"])
def test_other_roles_are_refused(monkeypatch, fakes, role_name):
    share, _audit, _sent = fakes
    act_as(monkeypatch, role_name)

    assert open_folder()["status"] == 403
    share.assert_not_awaited()


@pytest.mark.parametrize("role_name", ["admin", "provost", "president"])
def test_packet_not_yet_sent_to_the_viewer_is_refused(monkeypatch, fakes, role_name):
    share, audit, sent = fakes
    sent.return_value = False
    act_as(monkeypatch, role_name)

    result = open_folder()

    assert result["status"] == 403
    share.assert_not_awaited()
    audit.assert_not_awaited()


def test_sharepoint_failure_is_reported_without_a_redirect(monkeypatch, fakes):
    share, audit, _sent = fakes
    share.side_effect = OSError("Could not share review folder")
    act_as(monkeypatch, "president")

    result = open_folder()

    assert result["status"] == 502
    audit.assert_not_awaited()


def test_bad_review_id_is_rejected(monkeypatch, fakes):
    act_as(monkeypatch, "president")

    assert open_folder("abc")["status"] == 400


def test_opening_the_folder_fills_in_missing_form_pdfs(monkeypatch, fakes):
    refresh = AsyncMock()
    monkeypatch.setattr(handler, "refresh_review_pdfs", refresh)
    act_as(monkeypatch, "admin")

    open_folder()

    refresh.assert_awaited_once_with(4)


def test_a_pdf_failure_still_opens_the_folder(monkeypatch, fakes):
    monkeypatch.setattr(handler, "refresh_review_pdfs", AsyncMock(side_effect=OSError("Could not reach SharePoint")))
    act_as(monkeypatch, "admin")

    assert open_folder() == {"status": 302, "url": FOLDER_URL}


def test_opening_the_folder_copies_a_forwarded_dossier_in(monkeypatch, fakes):
    copy = AsyncMock()
    monkeypatch.setattr(handler, "copy_dossier_quietly", copy)
    act_as(monkeypatch, "admin")

    open_folder()

    copy.assert_awaited_once_with(4)
