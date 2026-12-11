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
from app.lib.fet_forms.form_pdf import refresh_quietly
from app.lib.fet_forms.form_pdf_refresh import refresh_dissent_pdf
from app.lib.fet_forms.form_uploads import delete_unused_paths
from app.lib.fet_forms.letter_file_lock import require_letter_stance_unlocked
from app.lib.fet_forms.review_form_access import require_additional_writer
from app.lib.request_ids import require_id
from app.repositories.fet_forms.comprehensive_review_repository import (
    KIND_ADDITIONAL,
    delete_own_additional_review,
    find_own_additional,
)
from app.repositories.fet_forms.form_payloads import load_comprehensive_payload
from app.lib.email.fet_emails import COMPREHENSIVE_DOCUMENT
from app.lib.email.review_notifications import notify_member_dissent

ADDITIONAL_REVIEW = ComprehensiveKind(
    draft_kind=KIND_ADDITIONAL,
    stance="additional",
    noun="an additional comprehensive review",
    not_found="Additional comprehensive review not found",
    require_writer=require_additional_writer,
    require_submitter=require_additional_writer,
    find_own=find_own_additional,
    refresh_pdf=lambda review_id, actor_id: refresh_quietly(refresh_dissent_pdf, review_id, actor_id),
    notify_submitted=lambda review_id, actor_id: notify_member_dissent(review_id, actor_id, COMPREHENSIVE_DOCUMENT),
)


async def handle_put_additional_comprehensive_review(req):
    return await put_review(req, ADDITIONAL_REVIEW)


async def require_additional_comprehensive_review_upload(req):
    await open_review_file_upload(req, ADDITIONAL_REVIEW)


async def handle_post_additional_comprehensive_review_file(req):
    return await post_review_file(req, ADDITIONAL_REVIEW)


async def handle_post_additional_comprehensive_review_submit(req):
    return await submit_review(req, ADDITIONAL_REVIEW)


async def handle_delete_additional_comprehensive_review(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_additional_writer(
        req,
        review_id,
        "You cannot delete an additional comprehensive review",
    )
    await require_letter_stance_unlocked(access["review"], "additional")
    removed = await delete_own_additional_review(review_id, access["actor"]["id"])

    if not removed:
        raise HttpError(404, "Additional comprehensive review not found")

    await delete_unused_paths(removed)

    def summarize(who):
        return action_summary(
            who,
            "deleted an additional comprehensive review",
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
