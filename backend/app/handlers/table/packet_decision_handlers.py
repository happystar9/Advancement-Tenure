import logging

from app.db import query
from app.errors import HttpError
from app.lib.audit.audit_summary import (
    action_summary,
    packet_clause,
    possessive,
)
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_staff_actor
from app.lib.docs.review_access import sync_review_access
from app.lib.docs.review_sharepoint_grant import share_review_folder_with_role
from app.lib.fet_forms.form_pdf_refresh import refresh_synopsis_pdf
from app.lib.fet_forms.recommendation_letter import (
    LETTER_ALL_AGREED_SQL,
    LETTER_EXISTS_SQL,
)
from app.handlers.table.packet_decision_lock import (
    DECISION_COLUMNS_SQL,
    require_decision_open,
    unchanged_since_check_sql,
)
from app.lib.request_ids import require_id
from app.lib.people.names import full_name
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.review_folder_grants import close_open_team_windows
from app.lib.email.review_notifications import (
    notify_provost_declined,
    notify_provost_recommended,
    notify_sent_to_provost,
)

logger = logging.getLogger("app")
ACCESS_NOT_ENDED = (
    "The packet was sent to the Provost, but FET access could not be ended. "
    "Open Sharepoint Access and revoke the team's access for this review."
)


async def end_fet_access(review_id):
    try:
        closed = await close_open_team_windows(review_id)
    except Exception:
        logger.exception("Review %s was sent to the Provost but FET access was not ended", review_id)
        return None

    if not closed:
        return []

    # A failed SharePoint removal must not stop the forward; it is retried later.
    try:
        await sync_review_access(review_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s FET access ended; SharePoint removal will be retried.", review_id)

    return [full_name(row.get("first_name"), row.get("last_name")) for row in closed]


def _recommend_from_body(req):
    body = req.body if isinstance(req.body, dict) else {}
    is_recommended = body.get("recommend")

    if not isinstance(is_recommended, bool):
        raise HttpError(400, "Choose recommend or don't recommend for the A&T recommendation")

    return is_recommended


# The A&T letter is locked once the packet is sent, so its PDF is built here, once.
async def _save_at_letter_pdf(review_id):
    try:
        await refresh_synopsis_pdf(review_id)
    except Exception as error:
        logger.exception("Could not save the A&T letter PDF for review %s", review_id)
        raise HttpError(
            502,
            "The A&T letter PDF could not be saved to SharePoint, so the packet was not sent. Try again.",
        ) from error


async def handle_patch_at_forward(req):
    review_id = require_id(req.params.get("reviewId"), "review")
    staff = await require_staff_actor(req, "admin", "Only an admin can send a packet to the Provost")
    staff_id = staff.get("id")
    is_recommended = _recommend_from_body(req)

    result = await query(
        f"""SELECT fet_forward, at_forward,
                   ({LETTER_EXISTS_SQL}) AS has_letter,
                   ({LETTER_ALL_AGREED_SQL}) AS members_agreed
            FROM review rv WHERE rv.id = $1""",
        [review_id],
    )
    if not result.rows:
        raise HttpError(404, "Review not found")
    current = result.rows[0]
    if current.get("at_forward"):
        return {"status": 200, "json": {"sent": True}}
    if not current.get("fet_forward"):
        raise HttpError(409, "The FET has not sent this packet to A&T")
    if not current.get("has_letter") or not current.get("members_agreed"):
        raise HttpError(409, "The FET recommendation letter must be complete and approved by all FET members")

    await _save_at_letter_pdf(review_id)

    # The Provost and President start at Recommend when A&T recommended; otherwise each of them chooses.
    updated = await query(
        """UPDATE review SET at_recommend = $2, at_recommend_changed_at = NOW(),
                   at_forward = TRUE, at_changed_at = NOW(),
                   provost_forward = CASE WHEN provost_changed_at IS NOT NULL THEN provost_forward
                                          WHEN $2 THEN TRUE END,
                   pres_approve = CASE WHEN pres_changed_at IS NOT NULL THEN pres_approve
                                       WHEN $2 THEN TRUE END,
                   updated_at = NOW(), updated_by_staff_id = $3, updated_by_faculty_id = NULL
           WHERE id = $1 AND ended_early_at IS NULL AND fet_forward = TRUE AND at_forward IS DISTINCT FROM TRUE""",
        [review_id, is_recommended, staff_id],
    )
    if updated.rowCount != 1:
        raise HttpError(409, "This packet's status changed. Reload the page and try again")
    revoked = await end_fet_access(review_id)
    await share_review_folder_with_role(review_id, "provost")
    await share_review_folder_with_role(review_id, "president")
    review = await find_review_form_context(review_id)
    label = "recommend" if is_recommended else "don't recommend"
    await record_audit(req, {
        "action": "edit", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(
            actor, f"recorded the A&T recommendation \"{label}\" and sent",
            packet_clause(review, "the Provost and the President"),
        ),
        "details": {
            "reviewId": review_id, "from": "A&T", "to": "Provost and President",
            "recommend": is_recommended,
            "fetAccessEndedFor": revoked or [],
            "isFetAccessEndFailed": revoked is None,
        },
    })
    await notify_sent_to_provost(review_id)
    if revoked is None:
        return {"status": 200, "json": {"sent": True, "accessWarning": ACCESS_NOT_ENDED}}
    return {"status": 200, "json": {"sent": True}}


async def handle_patch_provost_forward(req):
    review_id = require_id(req.params.get("reviewId"), "review")
    staff = await require_staff_actor(req, "provost", "Only Provost staff can send a packet to the President")
    staff_id = staff.get("id")

    result = await query(
        f"""SELECT rv.at_forward, rv.provost_forward, rv.provost_changed_at, {DECISION_COLUMNS_SQL}
            FROM review rv JOIN review_type rt ON rt.id = rv.type_id WHERE rv.id = $1""",
        [review_id],
    )
    if not result.rows:
        raise HttpError(404, "Review not found")
    current = result.rows[0]
    if not current.get("at_forward"):
        raise HttpError(409, "The packet has not been sent to the Provost")
    await require_decision_open(current)
    # Recommend is the default, so this only does something after a Not recommend.
    if current.get("provost_forward"):
        return {"status": 200, "json": {"sent": True}}

    # Switching back to Recommend brings back the President's default unless they already chose.
    # When A&T did not recommend, the President never had a default and still has to choose.
    updated = await query(
        f"""UPDATE review SET provost_forward = TRUE, provost_changed_at = NOW(),
                   pres_approve = CASE WHEN pres_changed_at IS NULL AND at_recommend THEN TRUE ELSE pres_approve END,
                   updated_at = NOW(), updated_by_staff_id = $2, updated_by_faculty_id = NULL
           WHERE id = $1 AND at_forward = TRUE AND provost_forward IS DISTINCT FROM TRUE
             AND {unchanged_since_check_sql(3)}""",
        [review_id, staff_id, current.get("pres_changed_at")],
    )
    if updated.rowCount != 1:
        raise HttpError(409, "This packet's status changed. Reload the page and try again")
    review = await find_review_form_context(review_id)
    name = str((review or {}).get("candidateName") or "").strip()
    target = f"{possessive(name)} packet as Provost" if name else "a packet as Provost"
    await record_audit(req, {
        "action": "edit", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "recommended", target),
        "details": {"reviewId": review_id, "decision": "recommended"},
    })
    await notify_provost_recommended(review_id)
    return {"status": 200, "json": {"sent": True}}


async def handle_patch_provost_decision(req):
    review_id = require_id(req.params.get("reviewId"), "review")
    staff = await require_staff_actor(req, "provost", "Only the Provost can decide on a packet")
    staff_id = staff.get("id")

    result = await query(
        f"""SELECT rv.at_forward, rv.provost_forward, rv.provost_changed_at, {DECISION_COLUMNS_SQL}
            FROM review rv JOIN review_type rt ON rt.id = rv.type_id WHERE rv.id = $1""",
        [review_id],
    )
    if not result.rows:
        raise HttpError(404, "Review not found")
    current = result.rows[0]
    if not current.get("at_forward"):
        raise HttpError(409, "The packet has not been sent to the Provost")
    await require_decision_open(current)
    # The Provost can switch until the review is final; a repeated Not recommend changes nothing.
    if current.get("provost_changed_at") is not None and current.get("provost_forward") is False:
        return {"status": 200, "json": {"approved": False}}

    updated = await query(
        f"""UPDATE review SET provost_forward = FALSE, provost_changed_at = NOW(),
                   pres_approve = CASE WHEN pres_changed_at IS NULL THEN NULL ELSE pres_approve END,
                   updated_at = NOW(), updated_by_staff_id = $2, updated_by_faculty_id = NULL
           WHERE id = $1 AND at_forward = TRUE AND {unchanged_since_check_sql(3)}""",
        [review_id, staff_id, current.get("pres_changed_at")],
    )
    if updated.rowCount != 1:
        raise HttpError(409, "This packet's status changed. Reload the page and try again")

    review = await find_review_form_context(review_id)
    name = str((review or {}).get("candidateName") or "").strip()
    target = f"{possessive(name)} packet as Provost" if name else "a packet as Provost"
    await record_audit(req, {
        "action": "edit", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "denied", target),
        "details": {"reviewId": review_id, "decision": "denied", "presidentMustChoose": True},
    })
    await notify_provost_declined(review_id)
    return {"status": 200, "json": {"approved": False}}


async def handle_patch_president_decision(req):
    review_id = require_id(req.params.get("reviewId"), "review")
    body = req.body if isinstance(req.body, dict) else {}
    approved = body.get("approved")
    if not isinstance(approved, bool):
        raise HttpError(400, "Decision must be approved or denied")
    staff = await require_staff_actor(req, "president", "Only the President can decide on a packet")
    staff_id = staff.get("id")

    result = await query(
        f"""SELECT rv.at_forward, {DECISION_COLUMNS_SQL}
            FROM review rv JOIN review_type rt ON rt.id = rv.type_id WHERE rv.id = $1""",
        [review_id],
    )
    if not result.rows:
        raise HttpError(404, "Review not found")
    current = result.rows[0]
    if not current.get("at_forward"):
        raise HttpError(409, "The packet has not been sent to the President")
    await require_decision_open(current)
    # The President can switch until the review is final. A repeat of the standing
    # choice changes nothing; a packet waiting on a choice (NULL) always records one.
    if current.get("pres_approve") is not None and bool(current.get("pres_approve")) == approved:
        return {"status": 200, "json": {"approved": approved}}

    updated = await query(
        f"""UPDATE review SET pres_approve = $2, pres_changed_at = NOW(), updated_at = NOW(),
                   updated_by_staff_id = $3, updated_by_faculty_id = NULL
           WHERE id = $1 AND at_forward = TRUE AND {unchanged_since_check_sql(4)}""",
        [review_id, approved, staff_id, current.get("pres_changed_at")],
    )
    if updated.rowCount != 1:
        raise HttpError(409, "This packet's status changed. Reload the page and try again")

    decision = "approved" if approved else "denied"
    review = await find_review_form_context(review_id)
    name = str((review or {}).get("candidateName") or "").strip()
    target = f"{possessive(name)} packet as President" if name else "a packet as President"
    await record_audit(req, {
        "action": "edit", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, decision, target),
        "details": {"reviewId": review_id, "decision": decision},
    })
    return {"status": 200, "json": {"approved": approved}}
