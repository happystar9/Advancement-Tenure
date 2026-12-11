import pytest

from app.errors import HttpError
from app.lib.fet_forms.form_work_product import (
    apply_draft_write,
    assert_is_draft,
)


def test_draft_lock_rejects_writes_after_submit():
    with pytest.raises(HttpError) as exc_info:
        assert_is_draft({"status": "submitted"})

    assert exc_info.value.status_code == 409
    assert str(exc_info.value) == "Already submitted"

    with pytest.raises(HttpError) as exc_info:
        apply_draft_write({"status": "submitted"}, {"source": "form", "payload": {}})

    assert exc_info.value.status_code == 409


def test_draft_lock_switches_a_file_draft_to_form_and_a_form_draft_to_file():
    as_form = apply_draft_write(
        {"status": "draft", "source": "file", "doc_id": 31},
        {"source": "form", "payload": {"header": {}}},
    )

    assert as_form["source"] == "form"
    assert as_form["docId"] is None
    assert as_form["payload"] == {"header": {}}

    as_file = apply_draft_write(
        {"status": "draft", "source": "form", "payload": {"header": {}}},
        {"source": "file", "docId": 44},
    )

    assert as_file["source"] == "file"
    assert as_file["payload"] is None
    assert as_file["docId"] == 44
