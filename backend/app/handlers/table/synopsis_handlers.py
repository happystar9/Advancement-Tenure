import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.content_disposition import content_disposition_header
from app.lib.docs.file_store import delete_file, read_file, save_file
from app.lib.docs.storage_location import SYNOPSIS, folder_for_review
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.review_synopsis import (
    SYNOPSIS_TEXT_LIMIT,
    require_atc,
    require_letter_open,
    require_reader,
    synopsis_dto,
    text_verb,
)
from app.lib.file_response_headers import file_response_headers
from app.lib.request_ids import require_id
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.fet_forms.review_synopsis_repository import (
    delete_synopsis,
    find_synopsis,
    find_synopsis_text,
    review_exists,
    save_synopsis,
    save_synopsis_text,
)

logger = logging.getLogger("app")


async def handle_get_synopsis(req):
    await require_reader(req)
    review_id = require_id(req.params.get("reviewId"), "review")
    if not await review_exists(review_id):
        raise HttpError(404, "Review not found")
    return {"status": 200, "json": {
        "file": synopsis_dto(await find_synopsis(review_id)),
        "text": await find_synopsis_text(review_id),
    }}


async def handle_get_synopsis_file(req):
    await require_reader(req)
    review_id = require_id(req.params.get("reviewId"), "review")
    row = await find_synopsis(review_id)
    if not row:
        raise HttpError(404, "Interview notes not found")
    try:
        content = await read_file(row["file_path"])
    except Exception as error:
        logger.exception("Could not read the interview notes for review %s at %s", review_id, row["file_path"])
        raise HttpError(404, "Interview notes file not found") from error
    disposition = content_disposition_header(row["name"], "attachment", "interview-notes")
    return {
        "status": 200,
        "content": content,
        "media_type": row["mime"],
        "headers": file_response_headers({"Content-Disposition": disposition}),
    }


async def handle_put_synopsis_text(req):
    staff = await require_atc(req)
    review_id = require_id(req.params.get("reviewId"), "review")
    body = req.body if isinstance(req.body, dict) else {}
    text = body.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Notes text must be a string")
    text = text.strip()
    if len(text) > SYNOPSIS_TEXT_LIMIT:
        raise HttpError(400, f"Notes text must be {SYNOPSIS_TEXT_LIMIT} characters or fewer")
    await require_letter_open(review_id)
    existing = await find_synopsis_text(review_id)
    if existing == text:
        return {"status": 200, "json": {"text": text}}
    await save_synopsis_text(review_id, text, staff.get("id"))
    review = await find_review_form_context(review_id)
    verb = text_verb(existing, text)
    await record_audit(req, {
        "action": "edit",
        "tableName": "review",
        "rowId": review_id,
        "summary": lambda actor: action_summary(
            actor,
            f"{verb} the interview notes text",
            candidate_clause(actor, review),
        ),
        "details": {"reviewId": review_id, "length": len(text)},
    })
    return {"status": 200, "json": {"text": text}}


async def require_synopsis_upload(req):
    """Checks an interview notes upload is allowed; runs before the file is read."""
    await require_atc(req)
    review_id = require_id(req.params.get("reviewId"), "review")
    await require_letter_open(review_id)

    return review_id


async def handle_post_synopsis(req):
    review_id = await require_synopsis_upload(req)
    upload = read_form_upload(req.file)
    existing = await find_synopsis(review_id)
    file_path = await save_file(
        upload["file"].buffer,
        upload["file"].originalname,
        await folder_for_review(review_id, SYNOPSIS),
    )
    row = await save_synopsis(review_id, upload["name"], file_path, upload["docType"])
    if row is None:
        raise HttpError(404, "Interview notes not found")
    review = await find_review_form_context(review_id)
    verb = "replaced" if existing else "uploaded"
    await record_audit(req, {
        "action": "edit" if existing else "add",
        "tableName": "doc",
        "rowId": row["id"],
        "summary": lambda actor: action_summary(
            actor,
            f"{verb} the interview notes",
            candidate_clause(actor, review),
        ),
        "details": {"reviewId": review_id, "name": upload["name"]},
    })
    return {"status": 200 if existing else 201, "json": synopsis_dto(row)}


async def handle_delete_synopsis(req):
    await require_atc(req)
    review_id = require_id(req.params.get("reviewId"), "review")
    await require_letter_open(review_id)
    removed = await delete_synopsis(review_id)
    if not removed:
        raise HttpError(404, "A&T letter file not found")
    for path in removed["unusedPaths"]:
        await delete_file(path)
    review = await find_review_form_context(review_id)
    await record_audit(req, {
        "action": "remove",
        "tableName": "doc",
        "rowId": removed["docId"],
        "summary": lambda actor: action_summary(
            actor,
            "removed the interview notes",
            candidate_clause(actor, review),
        ),
        "details": {"reviewId": review_id, "name": removed["name"]},
    })
    return {"status": 200, "json": {"removed": True}}
