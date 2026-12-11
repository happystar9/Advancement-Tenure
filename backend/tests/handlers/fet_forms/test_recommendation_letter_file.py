import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.handlers.fet_forms import recommendation_letter_handlers as handler
from app.request_view import RequestView

FOLDER = "Jane Doe/Reviews/FET Tenure 2026/Letters/Letter of Recommendation"
OLD_PATH = f"{FOLDER}/LoR.pdf"
ARCHIVE = {"version": 2, "archived_path": f"{FOLDER}/v2-LoR.pdf", "paths": []}
RESPONSES = [{"authorRole": "chair", "isSubmitted": True, "content": "Agreed."}]


def request():
    return RequestView(params={"reviewId": "7"}, query={}, body={})


def stub_upload(monkeypatch, existing, save_file):
    access = {"actor": {"id": 3}, "review": {"id": 7, "candidateId": 9}}
    upload = {"name": "letter", "docType": "pdf", "file": SimpleNamespace(buffer=b"%PDF", originalname="x.pdf")}
    stubs = {
        "archive": AsyncMock(return_value=ARCHIVE),
        "restore": AsyncMock(),
        "move_doc_path": AsyncMock(),
        "save_letter": AsyncMock(return_value={"id": 1}),
        "archive_responses": AsyncMock(),
    }

    monkeypatch.setattr(handler, "require_recommendation_letter_writer", AsyncMock(return_value=access))
    monkeypatch.setattr(handler, "require_letter_files_unlocked", AsyncMock())
    monkeypatch.setattr(handler, "read_pdf_upload", lambda _file: upload)
    monkeypatch.setattr(handler, "find_by_review_id", AsyncMock(return_value=existing))
    monkeypatch.setattr(handler, "lor_folder", AsyncMock(return_value=FOLDER))
    monkeypatch.setattr(handler, "save_file", save_file)
    monkeypatch.setattr(handler, "archive_current_letter", stubs["archive"])
    monkeypatch.setattr(handler, "restore_archived_letter", stubs["restore"])
    monkeypatch.setattr(handler, "move_doc_path", stubs["move_doc_path"])
    monkeypatch.setattr(handler, "save_letter", stubs["save_letter"])
    monkeypatch.setattr(handler, "archive_responses_quietly", stubs["archive_responses"])
    monkeypatch.setattr(handler, "find_responses_by_review_id", AsyncMock(return_value=["row"]))
    monkeypatch.setattr(handler, "superseded_responses", lambda _rows, _review: RESPONSES)
    monkeypatch.setattr(handler, "insert_upload_doc", AsyncMock(return_value=11))
    monkeypatch.setattr(handler, "to_recommendation_letter_dto", lambda row: row)

    return stubs


def test_first_letter_is_saved_as_lor_without_archiving(monkeypatch):
    save_file = AsyncMock(return_value=OLD_PATH)
    stubs = stub_upload(monkeypatch, None, save_file)

    result = asyncio.run(handler.handle_post_recommendation_letter_file(request()))

    assert result["status"] == 201
    save_file.assert_awaited_once_with(b"%PDF", "LoR.pdf", FOLDER)
    stubs["archive"].assert_not_awaited()
    stubs["archive_responses"].assert_not_awaited()


def test_replacing_the_letter_versions_the_old_letter_and_responses(monkeypatch):
    save_file = AsyncMock(return_value=OLD_PATH)
    stubs = stub_upload(monkeypatch, {"doc_id": 11, "file_path": OLD_PATH}, save_file)

    result = asyncio.run(handler.handle_post_recommendation_letter_file(request()))

    assert result["status"] == 200
    stubs["archive"].assert_awaited_once_with(FOLDER, OLD_PATH)
    stubs["move_doc_path"].assert_awaited_once_with(OLD_PATH, ARCHIVE["archived_path"])
    stubs["archive_responses"].assert_awaited_once_with(FOLDER, RESPONSES, 2)
    save_call = stubs["save_letter"].await_args

    assert save_call is not None
    assert save_call.kwargs["file_path"] == OLD_PATH


def test_failed_upload_puts_the_old_letter_back(monkeypatch):
    save_file = AsyncMock(side_effect=OSError("Could not save file"))
    stubs = stub_upload(monkeypatch, {"doc_id": 11, "file_path": OLD_PATH}, save_file)

    with pytest.raises(OSError):
        asyncio.run(handler.handle_post_recommendation_letter_file(request()))

    stubs["restore"].assert_awaited_once_with(ARCHIVE, OLD_PATH)
    stubs["move_doc_path"].assert_not_awaited()
    stubs["save_letter"].assert_not_awaited()
