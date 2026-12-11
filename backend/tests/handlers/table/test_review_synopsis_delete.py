import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import synopsis_handlers as delete_synopsis
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import OPEN_LETTER, REVIEW
from tests.handlers.table.synopsis_modules import ACTING_MODULES, patch_synopsis


@pytest.fixture
def remove(monkeypatch, act_as):
    act_as("atc", *ACTING_MODULES)
    mocks = SimpleNamespace(
        find_letter_lock=AsyncMock(return_value=OPEN_LETTER),
        delete_synopsis=AsyncMock(return_value={"docId": 41, "name": "notes.pdf", "unusedPaths": ["reviews/7/notes.pdf"]}),
        delete_file=AsyncMock(),
        find_review_form_context=AsyncMock(return_value=REVIEW),
        record_audit=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        patch_synopsis(monkeypatch, name, mock)

    return mocks


def delete(review_id="7"):
    return asyncio.run(delete_synopsis.handle_delete_synopsis(RequestView(params={"reviewId": review_id})))


def test_delete_removes_the_file_and_records_it(remove):
    result = delete()

    assert result == {"status": 200, "json": {"removed": True}}
    remove.delete_synopsis.assert_awaited_once_with(7)
    remove.delete_file.assert_awaited_once_with("reviews/7/notes.pdf")
    remove.record_audit.assert_awaited_once()


def test_delete_reports_missing_file(remove):
    remove.delete_synopsis.return_value = None

    with pytest.raises(HttpError) as error:
        delete()

    assert error.value.status_code == 404
    remove.delete_file.assert_not_awaited()
