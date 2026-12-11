from app.errors import HttpError
from app.lib.audit.record_audit import record_audit
from app.lib.docs.file_store import delete_file
from app.lib.fet_forms.letter_files import (
    attachment_file_name,
    response_folder,
    response_role,
    save_response_text_quietly,
)
from app.lib.fet_forms.letter_response import (
    RESPONSE_CATEGORY,
    parse_response_content,
    read_response_upload,
    require_letter_response_access,
    require_letter_response_writer,
)
from app.lib.fet_forms.form_uploads import require_candidate, store_form_upload
from app.lib.request_ids import require_id, parse_positive_int
from app.repositories.fet_forms.letter_response_repository import (
    find_own_response,
    load_letter_responses,
)
from app.repositories.fet_forms.response_version_repository import (
    attach_response_file,
    detach_response_file,
    save_draft_response,
    submit_response,
)
from app.lib.email.review_notifications import notify_response_submitted


async def handle_get_letter_responses(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_letter_response_access(req, review_id)

    return {
        "status": 200,
        "json": await load_letter_responses(
            review=access["review"],
            viewer_kind=access["kind"],
            can_write=access["canWrite"],
            actor_id=access["actor"]["id"],
        ),
    }


async def handle_put_letter_response(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_letter_response_writer(req, review_id)
    body = req.body if isinstance(req.body, dict) else None
    content = parse_response_content(body.get("content") if body else None)

    await save_draft_response(review_id, access["actor"]["id"], content)

    return {
        "status": 200,
        "json": await load_letter_responses(
            review=access["review"],
            viewer_kind=access["kind"],
            can_write=access["canWrite"],
            actor_id=access["actor"]["id"],
        ),
    }


async def open_letter_response_upload(req):
    """Checks a letter response upload is allowed; runs before the file is read."""
    review_id = require_id(req.params.get("reviewId"), "review")

    return review_id, await require_letter_response_writer(req, review_id)


async def handle_post_letter_response_file(req):
    review_id, access = await open_letter_response_upload(req)

    require_candidate(access["review"])

    upload = read_response_upload(req.file)
    _, doc_id = await store_form_upload(
        upload,
        await response_folder(review_id, response_role(access["actor"]["id"], access["review"])),
        access["review"],
        access["actor"]["id"],
        RESPONSE_CATEGORY,
        file_name=attachment_file_name(upload["file"].originalname),
    )

    await attach_response_file(review_id, access["actor"]["id"], doc_id)

    return {
        "status": 201,
        "json": await load_letter_responses(
            review=access["review"],
            viewer_kind=access["kind"],
            can_write=access["canWrite"],
            actor_id=access["actor"]["id"],
        ),
    }


async def handle_delete_letter_response_file(req):
    review_id = parse_positive_int(req.params.get("reviewId"))
    doc_id = parse_positive_int(req.params.get("docId"))

    if not review_id or not doc_id:
        raise HttpError(400, "Invalid file id")

    access = await require_letter_response_writer(req, review_id)
    released = await detach_response_file(review_id, access["actor"]["id"], doc_id)

    if released is None:
        raise HttpError(404, "Attached file not found")

    for path in released:
        await delete_file(path)

    return {
        "status": 200,
        "json": await load_letter_responses(
            review=access["review"],
            viewer_kind=access["kind"],
            can_write=access["canWrite"],
            actor_id=access["actor"]["id"],
        ),
    }


async def handle_post_letter_response_submit(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_letter_response_writer(req, review_id)
    existing = await find_own_response(review_id, access["actor"]["id"])
    body = req.body if isinstance(req.body, dict) else None
    content = parse_response_content(
        body.get("content") if body and body.get("content") is not None else (
            existing.get("content") if existing else None
        )
    )

    attachments = existing.get("attachments") if existing else None

    if not content.strip() and len(attachments or []) == 0:
        raise HttpError(400, "Add a written response or a supporting file before sending")

    submitted = await submit_response(review_id, access["actor"]["id"], content)

    payload = await load_letter_responses(
        review=access["review"],
        viewer_kind=access["kind"],
        can_write=access["canWrite"],
        actor_id=access["actor"]["id"],
    )

    if submitted["isNew"]:
        await record_response_submit(req, submitted)
        await save_response_text_quietly(review_id, payload.get("mine"))
        await notify_response_submitted(
            review_id, access["kind"], access["actor"],
            revision_id=submitted["id"] if submitted["isRevision"] else None,
        )

    return {"status": 200, "json": payload}


async def record_response_submit(req, submitted):
    kind = "a new version of their response" if submitted["isRevision"] else "a response"

    def summarize(who):
        return f"{who['personName']} submitted {kind} to the letter of recommendation."

    await record_audit(req, {
        "action": "add",
        "tableName": "response",
        "rowId": submitted["id"],
        "summary": summarize,
    })
