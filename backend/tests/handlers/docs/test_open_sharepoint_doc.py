
from app.handlers.docs.document_handlers import handle_open_sharepoint_doc
from app.request_view import RequestView
from tests.handler_result import run_handler

WEB_URL = "https://snow.sharepoint.com/sites/advancement/Shared%20Documents/app-files/plan.docx"


def _doc(doc_type):
    return {
        "id": 8,
        "name": f"plan.{doc_type}",
        "file_path": f"Jane Doe/Dossiers/plan.{doc_type}",
        "doc_type": doc_type,
        "faculty_id": 4,
        "first_name": "Jane",
        "last_name": "Doe",
    }


def _patch(monkeypatch, doc, url=WEB_URL):
    async def load(_req):
        return doc

    async def audit(_req, _doc):
        return None

    monkeypatch.setattr(
        "app.handlers.docs.document_handlers.load_viewable_doc",
        load,
    )
    monkeypatch.setattr(
        "app.handlers.docs.document_handlers._audit_open",
        audit,
    )
    monkeypatch.setattr(
        "app.handlers.docs.document_handlers.item_web_url",
        lambda _path: url,
    )


def test_any_stored_file_opens_its_sharepoint_address(monkeypatch):
    for doc_type in ("csv", "docx", "pdf", "svg", "png", "zip"):
        _patch(monkeypatch, _doc(doc_type))
        result = run_handler(handle_open_sharepoint_doc(RequestView(params={"docId": "8"})))

        assert result == {"status": 302, "url": WEB_URL}


def test_a_missing_sharepoint_file_is_not_found(monkeypatch):
    _patch(monkeypatch, _doc("docx"))

    def missing(_path):
        raise OSError("File not found")

    monkeypatch.setattr("app.handlers.docs.document_handlers.item_web_url", missing)
    result = run_handler(handle_open_sharepoint_doc(RequestView(params={"docId": "8"})))

    assert result["status"] == 404
