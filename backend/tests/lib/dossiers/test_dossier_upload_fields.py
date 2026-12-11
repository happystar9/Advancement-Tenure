from types import SimpleNamespace

import pytest

from app.errors import ValidationError
from app.lib.docs.upload_files import file_name_from_upload
from app.lib.dossiers.dossier_uploads import (
    doc_type_from_upload,
    parse_optional_positive_int,
)


def test_upload_name_is_trimmed_and_capped():
    upload = SimpleNamespace(originalname="  " + "a" * 70 + ".pdf  ")

    assert file_name_from_upload(upload) == ("a" * 70)[:64]


def test_upload_doc_type_comes_from_the_extension():
    assert doc_type_from_upload(SimpleNamespace(originalname="Notes.PDF")) == "pdf"
    assert doc_type_from_upload(SimpleNamespace(originalname="no-extension")) == ""


def test_missing_upload_has_no_name_or_type():
    assert file_name_from_upload(None) == ""
    assert doc_type_from_upload(SimpleNamespace(originalname=None)) == ""


def test_optional_positive_int():
    assert parse_optional_positive_int("", "Invalid folder") is None
    assert parse_optional_positive_int("7", "Invalid folder") == 7

    with pytest.raises(ValidationError, match="^Invalid folder$"):
        parse_optional_positive_int("abc", "Invalid folder")
