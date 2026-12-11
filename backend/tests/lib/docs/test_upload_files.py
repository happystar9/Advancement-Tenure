from types import SimpleNamespace

import pytest

from app.errors import HttpError
from app.lib.docs.upload_files import (
    file_name_from_upload,
    is_allowed_form_upload_type,
    normalize_doc_type,
    read_form_upload,
    upload_name_from_file_name,
    upload_type_from_name,
)


def upload(name, buffer=b"x"):
    return SimpleNamespace(originalname=name, buffer=buffer)


def read_error(file, **options):
    with pytest.raises(HttpError) as exc_info:
        read_form_upload(file, **options)

    return exc_info.value.status_code, str(exc_info.value)


def test_upload_types_allows_pdf_and_docx_only():
    assert upload_type_from_name("review.pdf") == "pdf"
    assert upload_type_from_name("review.DOCX") == "docx"
    assert upload_type_from_name("review.doc") == "doc"
    assert upload_type_from_name(None) == ""
    assert is_allowed_form_upload_type("pdf") is True
    assert is_allowed_form_upload_type("docx") is True
    assert is_allowed_form_upload_type("doc") is False


def test_doc_type_is_trimmed_lowercased_and_loses_its_dot():
    assert normalize_doc_type(" .PDF ") == "pdf"
    assert normalize_doc_type(None) == ""


def test_upload_name_is_trimmed_and_capped_at_64():
    assert file_name_from_upload(upload("  " + "a" * 70 + ".pdf  ")) == "a" * 64
    assert file_name_from_upload(upload(None)) == ""
    assert file_name_from_upload(None) == ""
    assert upload_name_from_file_name("  notes.pdf ") == "notes.pdf"
    assert upload_name_from_file_name(None) == ""


def test_form_upload_rejects_a_doc_upload():
    assert read_error(upload("form.doc")) == (400, "File type is not allowed")


def test_form_upload_requires_a_file_and_a_name():
    assert read_error(None) == (400, "File is required")
    assert read_error(upload("form.pdf", b"")) == (400, "File is required")
    assert read_error(upload("   ")) == (400, "Name is required and must be 64 characters or fewer")


def test_form_upload_returns_name_type_and_file():
    file = upload("Review.PDF")

    assert read_form_upload(file) == {"name": "Review.PDF", "docType": "pdf", "file": file}


def test_restricted_upload_uses_its_own_type_error():
    options = {"allowed": {"pdf"}, "type_error": "Only PDF files are allowed"}

    assert read_error(upload("letter.docx"), **options) == (400, "Only PDF files are allowed")
    assert read_form_upload(upload("letter.pdf"), **options)["docType"] == "pdf"


def test_open_upload_accepts_any_extension_but_requires_one():
    assert read_form_upload(upload("notes.txt"), allowed=None)["docType"] == "txt"
    assert read_error(upload("notes"), allowed=None) == (400, "File type is not allowed")
