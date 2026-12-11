from app.db import with_transaction
from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.docs.file_store import save_file
from app.lib.fet_forms.viewer_filter import (
    is_letter_released,
    released_letter,
    review_viewer,
)
from app.lib.fet_forms.ended_access import members_pending_message
from app.lib.fet_forms.form_d import comprehensive_share_error
from app.lib.fet_forms.letter_file_lock import (
    require_letter_files_unlocked,
    require_letter_stance_unlocked,
)
from app.lib.fet_forms.letter_files import (
    LOR_FILE_NAME,
    archive_current_letter,
    archive_responses_quietly,
    lor_folder,
    restore_archived_letter,
    superseded_responses,
)
from app.lib.fet_forms.recommendation_letter import (
    LETTER_CATEGORY,
    all_members_agreed,
    all_recipient_flags,
    parse_agreement_status,
    read_pdf_upload,
    stored_approval_status,
    to_agreement_dto,
    to_recommendation_letter_dto,
)
from app.lib.fet_forms.form_uploads import (
    delete_unused_paths,
    insert_upload_doc,
    require_candidate,
)
from app.lib.fet_forms.review_form_access import (
    require_actor,
    require_fet_assignment,
    require_recommendation_letter_writer,
    require_review_reader,
)
from app.lib.request_ids import require_id
from app.repositories.fet_forms.form_d_acknowledgment_repository import (
    lock_form_d_for_letter_share,
)
from app.repositories.fet_forms.form_doc_repository import move_doc_path
from app.repositories.fet_forms.form_payloads import load_letter_payload
from app.repositories.fet_forms.letter_response_repository import find_responses_by_review_id
from app.repositories.fet_forms.recommendation_letter_repository import (
    delete_letter,
    find_by_review_id,
    find_letter_agreements,
    save_letter,
    save_letter_mark,
    save_letter_share,
)
from app.repositories.fet_teams.fet_review_repository import find_open_fet_review
from app.lib.email.review_notifications import notify_letter_marked, notify_letter_shared, notify_letter_uploaded


async def handle_get_recommendation_letter(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    review = await require_review_reader(req, review_id)
    payload = await load_letter_payload(req, review_id)

    viewer = review_viewer(acting_from_request(req), review.get("candidateId"))

    if viewer:
        payload = released_letter(payload, is_letter_released(review, viewer))

    return {"status": 200, "json": payload}


async def open_recommendation_letter_upload(req):
    """Checks a recommendation letter upload is allowed; runs before the file is read."""
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_recommendation_letter_writer(req, review_id)
    await require_letter_files_unlocked(access["review"], "letter")

    return review_id, access


async def handle_post_recommendation_letter_file(req):
    review_id, access = await open_recommendation_letter_upload(req)
    actor = access["actor"]
    review = access["review"]

    require_candidate(review)

    upload = read_pdf_upload(req.file)
    existing = await find_by_review_id(review_id)
    folder = await lor_folder(review_id)
    archive = await archive_current_letter(folder, existing["file_path"]) if existing else None
    file_path = await save_new_letter(upload, folder, existing, archive)
    responses = await current_responses(review_id, review) if existing else []
    doc_id = existing.get("doc_id") if existing else None

    if not existing:
        doc_id = await insert_upload_doc(upload, review, actor["id"], LETTER_CATEGORY, file_path)

    row = await save_letter(
        review_id=review_id,
        doc_id=doc_id,
        actor_id=actor["id"],
        existing=existing,
        name=upload["name"],
        file_path=file_path,
    )

    if archive:
        await archive_responses_quietly(folder, responses, archive["version"])

    await notify_letter_uploaded(review_id, actor["id"], bool(existing))

    return {
        "status": 200 if existing else 201,
        "json": to_recommendation_letter_dto(row),
    }


async def current_responses(review_id, review):
    return superseded_responses(await find_responses_by_review_id(review_id), review)


async def save_new_letter(upload, folder, existing, archive):
    try:
        file_path = await save_file(upload["file"].buffer, LOR_FILE_NAME, folder)
    except OSError:
        if archive:
            await restore_archived_letter(archive, existing["file_path"])

        raise

    if archive:
        await move_doc_path(existing["file_path"], archive["archived_path"])

    return file_path


async def handle_delete_recommendation_letter(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_recommendation_letter_writer(req, review_id)
    await require_letter_files_unlocked(access["review"], "letter")

    responses = await current_responses(review_id, access["review"])
    removed = await delete_letter(review_id)

    if not removed:
        raise HttpError(404, "Letter of recommendation not found")

    await delete_unused_paths(removed)

    await archive_responses_quietly(await lor_folder(review_id), responses)

    return {"status": 200, "json": await load_letter_payload(req, review_id)}


async def handle_post_letter_agreement(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(req, review_id, "You cannot mark this letter")
    fac_review_id = access["facReviewId"]
    await require_letter_stance_unlocked(access["review"], "agreement")
    letter = await find_by_review_id(review_id)

    if not letter:
        raise HttpError(409, "Upload the letter before members can agree or disagree")

    body = req.body if isinstance(req.body, dict) else None
    status = parse_agreement_status(body.get("status") if body else None)

    async def write_mark(client):
        await save_letter_mark(
            client,
            fac_review_id=fac_review_id,
            status=stored_approval_status(status),
        )
        await notify_letter_marked(client, review_id, fac_review_id, status)

    await with_transaction(write_mark)

    return {"status": 200, "json": await load_letter_payload(req, review_id)}


async def handle_post_letter_share(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_recommendation_letter_writer(req, review_id)
    actor = access["actor"]
    letter = await find_by_review_id(review_id)

    if not letter:
        raise HttpError(409, "Upload the letter before it can be sent")

    agreements = await find_letter_agreements(review_id)

    agreement_dtos = [to_agreement_dto(item) for item in agreements]

    if not all_members_agreed(agreement_dtos):
        raise HttpError(409, members_pending_message(
            "All FET members must agree or disagree before the letter can be sent", agreement_dtos,
        ))

    async def write_share(client):
        form_d = await lock_form_d_for_letter_share(client, review_id)
        error = comprehensive_share_error(form_d["status"], form_d["acknowledgments"])

        if error:
            raise HttpError(409, error)

        await save_letter_share(
            client,
            review_id=review_id,
            flags=all_recipient_flags(),
            actor_id=actor["id"],
        )

    await with_transaction(write_share)
    await notify_letter_shared(review_id)

    return {"status": 200, "json": await load_letter_payload(req, review_id)}


async def handle_get_my_letter_review(req):
    access = await require_actor(req)
    actor = access["actor"]
    review = await find_open_fet_review(actor["id"], include_closed=True)

    if not review:
        return {"status": 200, "json": None}

    return {
        "status": 200,
        "json": {
            "reviewId": str(review["id"]),
            "reviewType": review["reviewType"],
            "targetRank": review.get("targetRank"),
            "facultyId": str(review["facultyId"]),
        },
    }
