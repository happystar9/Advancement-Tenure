from app.errors import HttpError
from app.lib.fet_forms.letter_file_lock import require_letter_stance_unlocked
from app.lib.fet_forms.letter_files import dissent_folder
from app.lib.fet_forms.recommendation_letter import DISSENT_CATEGORY, read_pdf_upload
from app.lib.fet_forms.form_uploads import (
    delete_replaced_file,
    delete_unused_paths,
    require_candidate,
    store_form_upload,
)
from app.lib.fet_forms.review_form_access import require_fet_assignment
from app.lib.request_ids import require_id
from app.repositories.fet_forms.form_payloads import load_letter_payload
from app.repositories.fet_forms.letter_dissent_repository import (
    delete_own_dissent,
    find_own_dissent,
    save_dissent,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_by_review_id,
)
from app.lib.email.fet_emails import LETTER_DOCUMENT
from app.lib.email.review_notifications import notify_member_dissent


async def open_letter_dissent_upload(req):
    """Checks a letter of dissent upload is allowed; runs before the file is read."""
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(
        req,
        review_id,
        "You cannot upload a letter of dissent for this review",
    )
    await require_letter_stance_unlocked(access["review"], "dissent")

    return review_id, access


async def handle_post_letter_dissent(req):
    review_id, access = await open_letter_dissent_upload(req)
    actor = access["actor"]
    review = access["review"]

    if not await find_by_review_id(review_id):
        raise HttpError(
            409,
            "Upload the letter of recommendation before a letter of dissent",
        )

    require_candidate(review)

    upload = read_pdf_upload(req.file)
    existing = await find_own_dissent(review_id, actor["id"])
    file_path, doc_id = await store_form_upload(
        upload,
        await dissent_folder(review_id),
        review,
        actor["id"],
        DISSENT_CATEGORY,
        doc_id=existing.get("doc_id") if existing else None,
    )

    await save_dissent(
        review_id=review_id,
        doc_id=doc_id,
        actor_id=actor["id"],
        existing=existing,
        name=upload["name"],
        file_path=file_path,
    )
    await delete_replaced_file(existing, file_path)

    await notify_member_dissent(review_id, actor["id"], LETTER_DOCUMENT)

    return {
        "status": 200 if existing else 201,
        "json": await load_letter_payload(req, review_id),
    }


async def handle_delete_letter_dissent(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(
        req,
        review_id,
        "You cannot delete a letter of dissent for this review",
    )
    actor = access["actor"]
    await require_letter_stance_unlocked(access["review"], "dissent")

    removed = await delete_own_dissent(review_id, actor["id"])

    if not removed:
        raise HttpError(404, "Letter of dissent not found")

    await delete_unused_paths(removed)

    return {"status": 200, "json": await load_letter_payload(req, review_id)}
