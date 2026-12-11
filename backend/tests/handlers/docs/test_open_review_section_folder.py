from unittest.mock import AsyncMock

import pytest

from app.handlers.docs import review_folder_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler

FOLDER_URL = "https://snow0.sharepoint.com/sites/at/Shared%20Documents/app-files/Sandra%20Foster/Reviews/Observations"
REVIEW_FOLDER = "Sandra Foster/Reviews/FET Tenure 2026"


@pytest.fixture
def fakes(monkeypatch):
    audit = AsyncMock()
    opened = []

    async def folder_for_review(review_id, section):
        return f"{REVIEW_FOLDER}/{section}"

    def item_web_url(path):
        opened.append(path)
        return FOLDER_URL

    monkeypatch.setattr(handler, "folder_for_review", folder_for_review)
    monkeypatch.setattr(handler, "item_web_url", item_web_url)
    monkeypatch.setattr(handler, "record_audit", audit)
    monkeypatch.setattr(handler, "refresh_review_pdfs", AsyncMock())
    monkeypatch.setattr(handler, "copy_dossier_quietly", AsyncMock())
    monkeypatch.setattr(handler, "find_review_form_context", AsyncMock(return_value={"candidateName": "Sandra Foster"}))

    return audit, opened


def act_as(monkeypatch, is_admin):
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {
        "faculty_id": None if is_admin else 6, "staff_id": None,
        "role_name": "admin" if is_admin else "fet_lead", "is_admin": is_admin,
    })


def open_section(section="observations", review_id="4"):
    req = RequestView(params={"reviewId": review_id, "section": section})

    return run_handler(handler.handle_open_review_section_folder(req))


@pytest.mark.parametrize("section, folder_name", [
    ("observations", "Course observations"),
    ("comprehensive", "Comprehensive review"),
    ("letters", "Letters"),
])
def test_admin_opens_each_section_folder(monkeypatch, fakes, section, folder_name):
    audit, opened = fakes
    act_as(monkeypatch, is_admin=True)

    result = open_section(section)

    assert result == {"status": 302, "url": FOLDER_URL}
    assert opened == [f"{REVIEW_FOLDER}/{folder_name}"]
    audit.assert_awaited_once()


def test_non_admin_is_refused(monkeypatch, fakes):
    audit, opened = fakes
    act_as(monkeypatch, is_admin=False)

    result = open_section()

    assert result["status"] == 403
    assert opened == []
    audit.assert_not_awaited()


def test_unknown_section_is_rejected(monkeypatch, fakes):
    act_as(monkeypatch, is_admin=True)

    assert open_section("dossier")["status"] == 400


def test_bad_review_id_is_rejected(monkeypatch, fakes):
    act_as(monkeypatch, is_admin=True)

    assert open_section(review_id="abc")["status"] == 400


def test_missing_folder_is_a_clear_not_found(monkeypatch, fakes):
    audit, _opened = fakes
    act_as(monkeypatch, is_admin=True)

    def missing(_path):
        raise OSError("File not found")

    monkeypatch.setattr(handler, "item_web_url", missing)
    result = open_section()

    assert result["status"] == 404
    assert "not been created" in result["json"]["error"]
    audit.assert_not_awaited()
