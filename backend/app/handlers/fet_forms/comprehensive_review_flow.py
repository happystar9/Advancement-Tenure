from dataclasses import dataclass
from typing import Any, Awaitable, Callable

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.docs.storage_location import COMPREHENSIVE, folder_for_review
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.form_d import form_d_submit_error, parse_form_d_payload
from app.lib.fet_forms.form_uploads import (
    delete_unused_paths,
    require_candidate,
    store_form_upload,
)
from app.lib.fet_forms.form_work_product import apply_draft_write, assert_is_draft
from app.lib.fet_forms.letter_file_lock import require_letter_stance_unlocked
from app.lib.request_ids import require_id
from app.repositories.fet_forms.comprehensive_review_repository import (
    KIND_ADDITIONAL,
    save_draft,
    submit_row,
)
from app.repositories.fet_forms.form_payloads import load_comprehensive_payload

FORM_D_CATEGORY = "Comprehensive Review (Form D)"


@dataclass(frozen=True)
class ComprehensiveKind:
    """What differs between the group review and a member's additional review."""

    draft_kind: str
    stance: str
    noun: str
    not_found: str
    require_writer: Callable[..., Awaitable[Any]]
    require_submitter: Callable[..., Awaitable[Any]]
    find_own: Callable[[Any, Any], Awaitable[Any]]
    refresh_pdf: Callable[[Any, Any], Awaitable[Any]]
    notify_submitted: Callable[[Any, Any], Awaitable[Any]]


async def _open_review(req, kind, require_access):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_access(req, review_id)
    await require_letter_stance_unlocked(access["review"], kind.stance)

    return review_id, access


async def _save_draft(kind, review_id, actor_id, existing, source, payload, doc_id):
    owner_faculty_id = actor_id if kind.draft_kind == KIND_ADDITIONAL else None

    return await save_draft(
        review_id=review_id,
        source=source,
        payload=payload,
        doc_id=doc_id,
        actor_id=actor_id,
        existing=existing,
        kind=kind.draft_kind,
        owner_faculty_id=owner_faculty_id,
    )


async def _record(req, action, row_id, verb, review):
    def summarize(who):
        return action_summary(who, verb, candidate_clause(who, review))

    await record_audit(
        req,
        {
            "action": action,
            "tableName": "comprehensive_review",
            "rowId": row_id,
            "summary": summarize,
        },
    )


async def put_review(req, kind):
    review_id, access = await _open_review(req, kind, kind.require_writer)
    actor = access["actor"]
    payload = parse_form_d_payload(req.body)

    existing = await kind.find_own(review_id, actor["id"])
    next_write = apply_draft_write(existing, {"source": "form", "payload": payload})
    saved = await _save_draft(
        kind, review_id, actor["id"], existing,
        next_write["source"], next_write["payload"], next_write["docId"],
    )
    await delete_unused_paths(saved)
    row = saved["row"]

    if not existing:
        await _record(req, "add", row["id"], f"started {kind.noun}", access.get("review"))

    return {
        "status": 200 if existing else 201,
        "json": await load_comprehensive_payload(req, review_id),
    }


async def open_review_file_upload(req, kind):
    """Checks a comprehensive review file upload is allowed; runs before the file is read."""
    return await _open_review(req, kind, kind.require_writer)


async def post_review_file(req, kind):
    review_id, access = await open_review_file_upload(req, kind)
    actor = access["actor"]
    review = access["review"]

    require_candidate(review)

    upload = read_form_upload(req.file)
    existing = await kind.find_own(review_id, actor["id"])

    apply_draft_write(existing, {"source": "file", "docId": 0})

    _, doc_id = await store_form_upload(
        upload,
        await folder_for_review(review_id, COMPREHENSIVE),
        review,
        actor["id"],
        FORM_D_CATEGORY,
    )
    saved = await _save_draft(kind, review_id, actor["id"], existing, "file", None, doc_id)
    await delete_unused_paths(saved)
    row = saved["row"]

    verb = f"uploaded {kind.noun} file" if existing else f"added {kind.noun} file"
    await _record(req, "edit" if existing else "add", row["id"], verb, review)

    return {
        "status": 200 if existing else 201,
        "json": await load_comprehensive_payload(req, review_id),
    }


async def submit_review(req, kind):
    review_id, access = await _open_review(req, kind, kind.require_submitter)
    actor = access["actor"]
    existing = await kind.find_own(review_id, actor["id"])

    if not existing:
        raise HttpError(404, kind.not_found)

    assert_is_draft(existing)

    if existing.get("source") == "form":
        error = form_d_submit_error(existing.get("payload"))

        if error:
            raise HttpError(400, error)

    row = await submit_row(existing, actor["id"])
    await kind.refresh_pdf(review_id, actor["id"])

    await _record(req, "edit", row["id"], f"submitted {kind.noun}", access.get("review"))
    await kind.notify_submitted(review_id, actor["id"])

    return {"status": 200, "json": await load_comprehensive_payload(req, review_id)}
