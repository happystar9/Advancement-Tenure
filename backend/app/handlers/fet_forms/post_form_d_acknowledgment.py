from app.db import with_transaction
from app.errors import HttpError
from app.lib.background import run_in_background_in_order
from app.lib.fet_forms.form_d import parse_ack_status, stored_ack_status
from app.lib.fet_forms.form_pdf import refresh_quietly
from app.lib.fet_forms.form_pdf_refresh import refresh_group_comprehensive_pdf
from app.lib.fet_forms.letter_file_lock import require_letter_stance_unlocked
from app.lib.fet_forms.review_form_access import require_fet_assignment
from app.lib.request_ids import require_id
from app.repositories.fet_forms.form_d_acknowledgment_repository import save_form_d_ack
from app.repositories.fet_forms.form_payloads import load_comprehensive_payload
from app.lib.email.review_notifications import notify_comprehensive_marked


async def handle_post_form_d_acknowledgment(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(
        req,
        review_id,
        "You cannot acknowledge this comprehensive review",
    )
    fac_review_id = access["facReviewId"]
    await require_letter_stance_unlocked(access["review"], "agreement")
    body = req.body if isinstance(req.body, dict) else None
    status = parse_ack_status(body.get("status") if body else None)

    async def write_mark(client):
        # Serialize acknowledgments with reopening so an old request cannot
        # acknowledge a draft after the lead clears the team's acknowledgments.
        result = await client.query(
            """SELECT status FROM comprehensive_review
               WHERE review_id = $1 AND kind = 'group' FOR UPDATE""",
            [review_id],
        )
        if not result.rows or result.rows[0]["status"] != "submitted":
            raise HttpError(409, "Submit the comprehensive review before members can agree or disagree")

        await save_form_d_ack(
            client,
            fac_review_id=fac_review_id,
            status=stored_ack_status(status),
        )
        await notify_comprehensive_marked(client, review_id, fac_review_id, status)

    await with_transaction(write_mark)
    run_in_background_in_order(
        ("comprehensive-pdf", review_id),
        lambda: refresh_quietly(refresh_group_comprehensive_pdf, review_id),
    )

    return {"status": 200, "json": await load_comprehensive_payload(req, review_id)}
