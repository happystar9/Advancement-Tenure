import asyncio
from unittest.mock import AsyncMock

import pytest

from app.handlers.docs import document_handlers
from app.lib.file_response_headers import FILE_CONTENT_SECURITY_POLICY
from app.request_view import RequestView
from app.routes.common import call_handler

SCRIPT_SVG = b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(document.cookie)</script></svg>"

SVG_DOC = {
    "id": 8,
    "name": "diagram.svg",
    "file_path": "Jane Doe/Dossiers/diagram.svg",
    "doc_type": "svg",
    "mime": "image/svg+xml",
    "faculty_id": 4,
    "first_name": "Jane",
    "last_name": "Doe",
}


@pytest.fixture(autouse=True)
def script_svg_doc(monkeypatch):
    monkeypatch.setattr(document_handlers, "load_viewable_doc", AsyncMock(return_value=SVG_DOC))
    monkeypatch.setattr(document_handlers, "read_file", AsyncMock(return_value=SCRIPT_SVG))
    monkeypatch.setattr(document_handlers, "record_audit", AsyncMock())
    monkeypatch.setattr(
        document_handlers,
        "acting_from_request",
        lambda _req: {"faculty_id": None, "role_name": "admin", "is_admin": True},
    )


def _serve(handler):
    """Builds the HTTP response the same way the doc routes do."""
    return asyncio.run(call_handler(handler, RequestView(params={"docId": "8"})))


@pytest.mark.parametrize(
    ("handler", "disposition"),
    [
        (document_handlers.handle_get_doc, "inline"),
        (document_handlers.handle_download_doc, "attachment"),
    ],
)
def test_svg_with_a_script_is_served_sandboxed(handler, disposition):
    response = _serve(handler)

    assert response.status_code == 200
    assert response.body == SCRIPT_SVG
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.headers["content-disposition"].startswith(disposition)
    assert response.headers["content-security-policy"] == FILE_CONTENT_SECURITY_POLICY
    assert response.headers["x-content-type-options"] == "nosniff"


def test_the_policy_sandboxes_the_page_and_never_allows_script():
    directives = [directive.strip() for directive in FILE_CONTENT_SECURITY_POLICY.split(";")]

    assert "sandbox" in directives
    assert "default-src 'none'" in directives
    assert not any(directive.startswith("script-src") for directive in directives)
    assert "allow-scripts" not in FILE_CONTENT_SECURITY_POLICY
