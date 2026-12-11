import asyncio
import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, owned_phrase
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request
from app.lib.content_disposition import content_disposition_header
from app.lib.docs.viewer_docs import require_doc_visible_to_viewer
from app.lib.docs.file_store import can_preview_doc, read_file
from app.lib.docs.graph_items import item_web_url
from app.lib.docs.review_access import require_review_access
from app.lib.docs.review_access_window import acting_needs_window
from app.lib.docs.review_sharepoint_grant import grant_owner
from app.lib.docs.storage_location import dossiers_folder, faculty_storage_folder
from app.lib.file_response_headers import file_response_headers
from app.lib.people.names import full_name
from app.lib.request_ids import require_id
from app.repositories.dossiers.dossier_lookup import find_doc_content

logger = logging.getLogger("app")


def _doc_headers(req, name, disposition):
    headers = {"Content-Disposition": content_disposition_header(name, disposition)}
    acting = acting_from_request(req)

    if acting_needs_window(acting["role_name"], acting["is_admin"]):
        headers["Cache-Control"] = "private, no-store"

    return file_response_headers(headers)


async def load_viewable_doc(req):
    doc_id = require_id(req.params.get("docId"), "document")

    doc = await find_doc_content(doc_id)

    if not doc:
        raise HttpError(404, "Document not found")

    await require_review_access(req, doc.get("faculty_id"))
    await require_doc_visible_to_viewer(req, doc.get("id"), doc.get("faculty_id"))

    return doc


async def send_doc(req, disposition):
    doc = await load_viewable_doc(req)

    if disposition == "inline" and not can_preview_doc(doc.get("doc_type")):
        raise HttpError(400, "Preview is not available for this file type")

    try:
        content = await read_file(doc.get("file_path"))
    except Exception:
        logger.exception("Could not read document %s at %s", doc.get("id"), doc.get("file_path"))

        raise HttpError(404, "Document not found")

    headers = _doc_headers(req, doc.get("name"), disposition)

    verb = "downloaded" if disposition == "attachment" else "viewed"
    doc_name = doc.get("name")
    owner_name = full_name(doc.get("first_name"), doc.get("last_name"))

    def summarize(who):
        return action_summary(
            who,
            f"{verb} {doc_name} from",
            owned_phrase(who, doc.get("faculty_id"), owner_name, "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "view",
            "tableName": "doc",
            "rowId": doc.get("id"),
            "summary": summarize,
        },
    )

    return {
        "status": 200,
        "content": content,
        "media_type": doc.get("mime") or "application/octet-stream",
        "headers": headers,
    }


async def handle_get_doc(req):
    return await send_doc(req, "inline")


async def handle_download_doc(req):
    return await send_doc(req, "attachment")


async def handle_open_sharepoint_doc(req):
    doc = await load_viewable_doc(req)

    await _grant_own_folder(req, doc)

    try:
        url = await asyncio.to_thread(item_web_url, doc.get("file_path"))
    except Exception:
        logger.exception(
            "Could not open document %s at %s",
            doc.get("id"),
            doc.get("file_path"),
        )

        raise HttpError(404, "Document not found")

    await _audit_open(req, doc)

    return {"status": 302, "url": url}


async def _grant_own_folder(req, doc):
    viewer_id = acting_from_request(req)["faculty_id"]
    owner_id = doc.get("faculty_id")

    if viewer_id is None or owner_id is None or int(viewer_id) != int(owner_id):
        return

    try:
        folder = dossiers_folder(await faculty_storage_folder(owner_id))
        await asyncio.to_thread(grant_owner, folder, doc.get("email"))
    except Exception:
        logger.exception("Could not give faculty %s access to their dossier folder", owner_id)


async def _audit_open(req, doc):
    doc_name = doc.get("name")
    owner_name = full_name(doc.get("first_name"), doc.get("last_name"))

    def summarize(who):
        return action_summary(
            who,
            f"viewed {doc_name} from",
            owned_phrase(who, doc.get("faculty_id"), owner_name, "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "view",
            "tableName": "doc",
            "rowId": doc.get("id"),
            "summary": summarize,
        },
    )
