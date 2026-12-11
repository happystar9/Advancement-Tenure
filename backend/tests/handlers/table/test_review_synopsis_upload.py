import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import synopsis_handlers as post_synopsis
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import OPEN_LETTER, REVIEW
from tests.handlers.table.synopsis_modules import ACTING_MODULES, patch_synopsis

SAVED_ROW = {
    "id": 41,
    "name": "notes.docx",
    "uploaded_at": None,
    "uploaded_by": "A&T Staff",
    "mime": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


@pytest.fixture
def upload(monkeypatch, act_as):
    act_as("atc", *ACTING_MODULES)
    mocks = SimpleNamespace(
        find_letter_lock=AsyncMock(return_value=OPEN_LETTER),
        find_synopsis=AsyncMock(return_value=None),
        folder_for_review=AsyncMock(return_value="reviews/7/synopsis"),
        save_file=AsyncMock(return_value="reviews/7/synopsis/notes.docx"),
        save_synopsis=AsyncMock(return_value=SAVED_ROW),
        find_review_form_context=AsyncMock(return_value=REVIEW),
        record_audit=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        patch_synopsis(monkeypatch, name, mock)

    return mocks


def post(file_name, review_id="7"):
    file = SimpleNamespace(originalname=file_name, buffer=b"file bytes")
    req = RequestView(params={"reviewId": review_id}, body=None, file=file)

    return asyncio.run(post_synopsis.handle_post_synopsis(req))


@pytest.mark.parametrize(
    ("file_name", "doc_type"),
    [("notes.docx", "docx"), ("Notes.PDF", "pdf")],
)
def test_upload_saves_the_doc_type_from_the_extension(upload, file_name, doc_type):
    result = post(file_name)

    assert result["status"] == 201
    upload.save_synopsis.assert_awaited_once_with(
        7, file_name, "reviews/7/synopsis/notes.docx", doc_type,
    )
    upload.record_audit.assert_awaited_once()


def test_upload_rejects_a_type_that_is_not_allowed(upload):
    with pytest.raises(HttpError) as error:
        post("notes.exe")

    assert error.value.status_code == 400
    upload.save_synopsis.assert_not_awaited()
