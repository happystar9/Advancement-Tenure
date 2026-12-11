import asyncio
from unittest.mock import AsyncMock

from app.handlers.table import synopsis_handlers
from app.lib.file_response_headers import FILE_CONTENT_SECURITY_POLICY
from app.request_view import RequestView

SYNOPSIS_ROW = {
    "name": "notes.pdf",
    "file_path": "reviews/7/synopsis/notes.pdf",
    "mime": "application/pdf",
}


def test_synopsis_download_is_sandboxed(monkeypatch):
    monkeypatch.setattr(synopsis_handlers, "require_reader", AsyncMock(return_value="admin"))
    monkeypatch.setattr(synopsis_handlers, "find_synopsis", AsyncMock(return_value=SYNOPSIS_ROW))
    monkeypatch.setattr(synopsis_handlers, "read_file", AsyncMock(return_value=b"%PDF"))

    result = asyncio.run(synopsis_handlers.handle_get_synopsis_file(RequestView(params={"reviewId": "7"})))

    assert result["status"] == 200
    assert result["headers"]["Content-Disposition"] == 'attachment; filename="notes.pdf"'
    assert result["headers"]["Content-Security-Policy"] == FILE_CONTENT_SECURITY_POLICY
    assert result["headers"]["X-Content-Type-Options"] == "nosniff"


def test_synopsis_download_with_a_non_latin1_name_has_a_latin1_header(monkeypatch):
    row = {**SYNOPSIS_ROW, "name": "Smith’s notes.pdf"}
    monkeypatch.setattr(synopsis_handlers, "require_reader", AsyncMock(return_value="admin"))
    monkeypatch.setattr(synopsis_handlers, "find_synopsis", AsyncMock(return_value=row))
    monkeypatch.setattr(synopsis_handlers, "read_file", AsyncMock(return_value=b"%PDF"))

    result = asyncio.run(synopsis_handlers.handle_get_synopsis_file(RequestView(params={"reviewId": "7"})))
    header = result["headers"]["Content-Disposition"]

    header.encode("latin-1")
    assert header.startswith('attachment; filename="Smith_s notes.pdf"; ')
