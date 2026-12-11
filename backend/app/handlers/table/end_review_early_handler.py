from app.db import query
from app.errors import HttpError
from app.handlers.table.packet_decision_handlers import end_fet_access
from app.lib.audit.audit_summary import action_summary, possessive
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_staff_actor
from app.lib.request_ids import require_id
from app.lib.table.final_decision import decision_fields, has_final_decision
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.fet_forms.review_form_repository import find_review_form_context

REASON_LIMIT = 1000
ACCESS_NOT_ENDED = (
    "The review was ended, but FET access could not be ended. "
    "Open Sharepoint Access and revoke the team's access for this review."
)


def read_reason(body):
    reason = body.get("reason") if isinstance(body, dict) else None

    if reason is None:
        return None

    if not isinstance(reason, str):
        raise HttpError(400, "The reason must be text")

    reason = reason.strip()

    if len(reason) > REASON_LIMIT:
        raise HttpError(400, f"The reason must be {REASON_LIMIT} characters or fewer")

    return reason or None


def _ended_target(review):
    name = str((review or {}).get("candidateName") or "").strip()

    return f"{possessive(name)} review early" if name else "a review early"


async def _require_open_review(review_id):
    result = await query(
        """SELECT rt.type AS review_type, rv.ended_early_at, rv.at_forward, rv.at_changed_at,
                  rv.pres_approve, rv.pres_changed_at, rv.bot_approve, rv.bot_changed_at
           FROM review rv
           JOIN review_type rt ON rt.id = rv.type_id
           WHERE rv.id = $1""",
        [review_id],
    )

    if not result.rows:
        raise HttpError(404, "Review not found")

    current = result.rows[0]

    if current.get("ended_early_at"):
        raise HttpError(409, "This review has already been ended early")

    if has_final_decision(decision_fields(current), await load_academic_semesters()):
        raise HttpError(409, "This review already has a final decision")


async def handle_post_end_review_early(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    reason = read_reason(req.body)
    staff = await require_staff_actor(req, "admin", "Only an admin can end a review early")
    staff_id = staff.get("id")

    await _require_open_review(review_id)

    updated = await query(
        """UPDATE review SET ended_early_at = NOW(), ended_early_by_staff_id = $2, ended_early_reason = $3,
                   updated_at = NOW(), updated_by_staff_id = $2, updated_by_faculty_id = NULL
           WHERE id = $1 AND ended_early_at IS NULL""",
        [review_id, staff_id, reason],
    )

    if updated.rowCount != 1:
        raise HttpError(409, "This review's status changed. Reload the page and try again")

    revoked = await end_fet_access(review_id)
    review = await find_review_form_context(review_id)

    await record_audit(req, {
        "action": "edit", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "ended", _ended_target(review)),
        "details": {
            "reviewId": review_id, "reason": reason,
            "fetAccessEndedFor": revoked or [], "isFetAccessEndFailed": revoked is None,
        },
    })

    if revoked is None:
        return {"status": 200, "json": {"endedEarly": True, "accessWarning": ACCESS_NOT_ENDED}}

    return {"status": 200, "json": {"endedEarly": True}}
