import re
from types import SimpleNamespace

import pytest

from app.errors import HttpError
from app.lib.fet_forms.recommendation_letter import (
    LETTER_CATEGORY,
    LETTER_EXISTS_SQL,
    read_pdf_upload,
    to_recommendation_letter_dto,
)


def test_read_pdf_upload_accepts_a_pdf_and_rejects_other_types():
    upload = read_pdf_upload(
        SimpleNamespace(originalname="letter.PDF", buffer=b"x")
    )

    assert upload["name"] == "letter.PDF"
    assert upload["docType"] == "pdf"

    with pytest.raises(HttpError) as exc_info:
        read_pdf_upload(SimpleNamespace(originalname="letter.docx", buffer=b"x"))

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "Only PDF files are allowed"

    with pytest.raises(HttpError) as exc_info:
        read_pdf_upload(SimpleNamespace(originalname="letter.doc", buffer=b"x"))

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "Only PDF files are allowed"


def test_read_pdf_upload_requires_a_file():
    with pytest.raises(HttpError) as exc_info:
        read_pdf_upload(None)

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "File is required"


def test_letter_doc_lookup_finds_the_fet_recommendation_letter_on_the_review_through_docs():
    assert LETTER_CATEGORY == "FET recommendation letter"
    assert re.search(r"dossier_category", LETTER_EXISTS_SQL)
    assert re.search(r"FET recommendation letter", LETTER_EXISTS_SQL)


def test_to_recommendation_letter_dto_maps_the_stored_letter_for_the_fet_team():
    assert to_recommendation_letter_dto(None) is None
    assert to_recommendation_letter_dto(
        {
            "id": 3,
            "review_id": 1,
            "doc_id": 44,
            "doc_name": "FET Letter.pdf",
            "updated_at": "2026-09-18T18:00:00.000Z",
            "uploaded_by": "Thomas Barnes",
        }
    ) == {
        "id": 3,
        "reviewId": 1,
        "docId": 44,
        "name": "FET Letter.pdf",
        "uploadedAt": "2026-09-18T18:00:00.000Z",
        "uploadedBy": "Thomas Barnes",
    }
