import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_acting_admin
from app.lib.docs.review_access import (
    group_review_access,
    permissions_configured,
    summarize_review_access,
    sync_review_access,
)
from app.lib.docs.review_access_window import utcnow
from app.lib.fet_teams.validate_fet_team import parse_member_ids
from app.lib.request_ids import parse_positive_int
from app.repositories.review_folder_grants import (
    close_open_team_windows,
    close_windows,
    find_grant,
    grant_open_windows,
    list_member_rows,
)


async def handle_get_review_access(req):
    require_acting_admin(req)
    rows = await list_member_rows()
    reviews = group_review_access(rows, utcnow())

    return {
        "status": 200,
        "json": {
            "configured": permissions_configured(),
            "summary": summarize_review_access(reviews),
            "reviews": reviews,
        },
    }


logger = logging.getLogger("app")


def _member_ids(body):
    values = body.get("memberIds") if isinstance(body, dict) else None

    if not isinstance(values, list) or not values:
        return None

    parsed = []

    for value in values:
        member_id = parse_positive_int(value)

        if member_id is None or member_id in parsed:
            return None

        parsed.append(member_id)

    return parsed


def _months(body):
    months = body.get("months") if isinstance(body, dict) else None

    if type(months) is not int or not 1 <= months <= 24:
        return None

    return months


async def handle_post_review_access(req):
    require_acting_admin(req)
    review_id = parse_positive_int(req.params.get("reviewId"))
    member_ids = _member_ids(req.body)
    months = _months(req.body)

    if not review_id or member_ids is None or months is None:
        raise HttpError(400, "Choose at least one team member and 1–24 months.")
    result = await grant_open_windows(review_id, member_ids, months)

    if result == "missing":
        raise HttpError(404, "Evaluation team not found")

    if result == "invalid":
        raise HttpError(400, "Choose people who are already on this evaluation team.")

    # A failed SharePoint sync must not stop the access change; it is retried later.
    try:
        await sync_review_access(review_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s dossier access will be retried.", review_id)

    return {"status": 200, "json": {"reviewId": review_id}}


async def handle_post_review_access_retry(req):
    require_acting_admin(req)
    review_id = parse_positive_int(req.params.get("reviewId"))

    if not review_id or await find_grant(review_id) is None:
        raise HttpError(404, "No dossier sharing found for this review")

    await sync_review_access(review_id, should_reset_attempts=True)
    grant = await find_grant(review_id) or {}

    return {
        "status": 200,
        "json": {
            "reviewId": review_id,
            "sharePointStatus": grant.get("status"),
            "lastError": grant.get("last_error"),
        },
    }


async def handle_post_review_access_revoke(req):
    require_acting_admin(req)
    review_id = parse_positive_int(req.params.get("reviewId"))
    body = req.body if isinstance(req.body, dict) else {}
    member_ids = parse_member_ids(body.get("memberIds"))

    if not review_id or not member_ids:
        raise HttpError(400, "Choose at least one team member.")

    result = await close_windows(review_id, member_ids)

    if result == "missing":
        raise HttpError(404, "Evaluation team not found")

    if result == "invalid":
        raise HttpError(400, "Choose people who are already on this evaluation team.")

    # A failed SharePoint sync must not stop the revoke; it is retried later.
    try:
        await sync_review_access(review_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s dossier access will be retried.", review_id)

    return {"status": 200, "json": {"reviewId": review_id}}


BULK_LIMIT = 500


async def handle_post_review_access_revoke_bulk(req):
    require_acting_admin(req)
    body = req.body if isinstance(req.body, dict) else {}
    review_ids = parse_member_ids(body.get("reviewIds"))

    if not review_ids or len(review_ids) > BULK_LIMIT:
        raise HttpError(400, f"Choose between 1 and {BULK_LIMIT} reviews.")

    revoked = {}
    failed = []

    for review_id in review_ids:
        try:
            closed = await close_open_team_windows(review_id)
        except Exception:
            logger.exception("Could not end FET access for review %s", review_id)
            failed.append(review_id)
            continue

        if closed:
            revoked[review_id] = len(closed)

    member_count = sum(revoked.values())
    await record_audit(req, {
        "action": "edit", "tableName": "fac_review",
        "summary": lambda actor: action_summary(
            actor, "revoked dossier access", f"for {member_count} FET members on {len(revoked)} reviews",
        ),
        "details": {"reviewIds": sorted(revoked), "memberCount": member_count, "failedReviewIds": failed},
    })

    return {
        "status": 200,
        "json": {"reviewCount": len(revoked), "memberCount": member_count, "failedReviewIds": failed},
    }
