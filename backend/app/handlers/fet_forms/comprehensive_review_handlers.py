from app.errors import HttpError
from app.handlers.fet_forms.comprehensive_review_flow import (
    ComprehensiveKind,
    open_review_file_upload,
    post_review_file,
    put_review,
    submit_review,
)
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request
from app.lib.fet_forms.viewer_filter import (
    is_letter_released,
    released_comprehensive,
    review_viewer,
)
from app.lib.fet_forms.form_pdf import refresh_quietly
from app.lib.fet_forms.form_pdf_refresh import refresh_group_comprehensive_pdf
from app.lib.fet_forms.form_uploads import delete_unused_paths
from app.lib.fet_forms.letter_file_lock import require_letter_stance_unlocked
from app.lib.fet_forms.review_form_access import (
    FET_COMPREHENSIVE_TYPES,
    require_comprehensive_submitter,
    require_comprehensive_writer,
    require_review_reader,
)
from app.lib.request_ids import require_id
from app.repositories.fet_forms.comprehensive_review_repository import (
    KIND_GROUP,
    delete_group_file,
    find_by_review_id,
    reopen_group_review,
)
from app.repositories.fet_forms.form_payloads import load_comprehensive_payload
from app.lib.email.review_notifications import notify_comprehensive_submitted


async def handle_get_comprehensive_review(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    review = await require_review_reader(req, review_id)
    payload = await load_comprehensive_payload(req, review_id)

    viewer = review_viewer(acting_from_request(req), review.get("candidateId"))

    if viewer:
        payload = released_comprehensive(payload, is_letter_released(review, viewer))

    return {"status": 200, "json": payload}


GROUP_REVIEW = ComprehensiveKind(
    draft_kind=KIND_GROUP,
    stance="comprehensive",
    noun="a comprehensive review",
    not_found="Comprehensive review not found",
    require_writer=require_comprehensive_writer,
    require_submitter=require_comprehensive_submitter,
    find_own=lambda review_id, _actor_id: find_by_review_id(review_id),
    refresh_pdf=lambda review_id, _actor_id: refresh_quietly(refresh_group_comprehensive_pdf, review_id),
    notify_submitted=notify_comprehensive_submitted,
)


async def handle_put_comprehensive_review(req):
    return await put_review(req, GROUP_REVIEW)


async def require_comprehensive_review_upload(req):
    await open_review_file_upload(req, GROUP_REVIEW)


async def handle_post_comprehensive_review_file(req):
    return await post_review_file(req, GROUP_REVIEW)


async def handle_delete_comprehensive_review_file(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    existing = await find_by_review_id(review_id)

    if not existing or existing.get("source") != "file":
        raise HttpError(404, "Uploaded comprehensive review not found")

    if existing.get("status") == "submitted":
        access = await require_comprehensive_submitter(req, review_id)
    else:
        access = await require_comprehensive_writer(req, review_id)

    await require_letter_stance_unlocked(access["review"], "comprehensive")
    removed = await delete_group_file(review_id)

    await delete_unused_paths(removed)

    def summarize(who):
        return action_summary(
            who,
            "removed an uploaded comprehensive review PDF",
            candidate_clause(who, access.get("review")),
        )

    await record_audit(
        req,
        {
            "action": "remove",
            "tableName": "comprehensive_review",
            "rowId": removed["id"],
            "summary": summarize,
        },
    )

    return {"status": 200, "json": await load_comprehensive_payload(req, review_id)}


async def handle_post_comprehensive_review_submit(req):
    return await submit_review(req, GROUP_REVIEW)


async def handle_post_comprehensive_review_reopen(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_comprehensive_submitter(req, review_id)
    if access["review"].get("reviewType") not in FET_COMPREHENSIVE_TYPES:
        raise HttpError(403, "Only FET comprehensive reviews can be reopened")

    await require_letter_stance_unlocked(access["review"], "comprehensive")

    row = await reopen_group_review(review_id, access["actor"]["id"])

    def summarize(who):
        return action_summary(
            who,
            "reopened a comprehensive review and cleared all member acknowledgments",
            candidate_clause(who, access.get("review")),
        )

    await record_audit(req, {
        "action": "edit",
        "tableName": "comprehensive_review",
        "rowId": row["id"],
        "summary": summarize,
    })

    return {"status": 200, "json": await load_comprehensive_payload(req, review_id)}
