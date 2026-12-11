import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_forms import form_uploads

UPLOAD = {"name": "Review", "docType": "pdf", "file": SimpleNamespace(buffer=b"%PDF", originalname="Review.pdf")}
REVIEW = {"id": 7, "candidateId": 9}


def stub_store(monkeypatch):
    save = AsyncMock(return_value="Reviews/Review.pdf")
    insert = AsyncMock(return_value=11)
    monkeypatch.setattr(form_uploads, "save_file", save)
    monkeypatch.setattr(form_uploads, "insert_form_file_doc", insert)

    return save, insert


def test_review_without_candidate_is_rejected():
    with pytest.raises(HttpError) as error:
        form_uploads.require_candidate({"candidateId": None})

    assert error.value.status_code == 400
    assert str(error.value) == "Review has no candidate"
    form_uploads.require_candidate(REVIEW)


def test_new_upload_is_saved_and_filed_for_the_candidate(monkeypatch):
    save, insert = stub_store(monkeypatch)

    stored = asyncio.run(form_uploads.store_form_upload(UPLOAD, "Reviews", REVIEW, 3, "Category"))

    assert stored == ("Reviews/Review.pdf", 11)
    save.assert_awaited_once_with(b"%PDF", "Review.pdf", "Reviews")
    insert.assert_awaited_once_with(
        candidate_faculty_id=9, actor_id=3, category_label="Category",
        name="Review", doc_type="pdf", file_path="Reviews/Review.pdf",
    )


def test_replacement_reuses_the_doc_and_can_rename_the_file(monkeypatch):
    save, insert = stub_store(monkeypatch)

    stored = asyncio.run(form_uploads.store_form_upload(
        UPLOAD, "Reviews", REVIEW, 3, "Category", doc_id=5, file_name="renamed.pdf",
    ))

    assert stored == ("Reviews/Review.pdf", 5)
    save.assert_awaited_once_with(b"%PDF", "renamed.pdf", "Reviews")
    insert.assert_not_awaited()


@pytest.mark.parametrize(
    ("existing", "deleted"),
    [
        (None, []),
        ({"file_path": None}, []),
        ({"file_path": "new.pdf"}, []),
        ({"file_path": "old.pdf"}, ["old.pdf"]),
    ],
)
def test_only_a_replaced_file_at_another_path_is_deleted(monkeypatch, existing, deleted):
    delete = AsyncMock()
    monkeypatch.setattr(form_uploads, "delete_file", delete)

    asyncio.run(form_uploads.delete_replaced_file(existing, "new.pdf"))

    assert [call.args[0] for call in delete.await_args_list] == deleted


@pytest.mark.parametrize(
    ("removed", "deleted"),
    [(None, []), ({}, []), ({"unusedPaths": None}, []), ({"unusedPaths": ["a.pdf", "b.pdf"]}, ["a.pdf", "b.pdf"])],
)
def test_unused_paths_are_deleted(monkeypatch, removed, deleted):
    delete = AsyncMock()
    monkeypatch.setattr(form_uploads, "delete_file", delete)

    asyncio.run(form_uploads.delete_unused_paths(removed))

    assert [call.args[0] for call in delete.await_args_list] == deleted
