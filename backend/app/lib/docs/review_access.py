import asyncio
import logging
from datetime import datetime, timedelta, timezone

from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.auth.roles import STAFF_ROLES
from app.lib.auth.office_scope import is_office_role, office_covers_owner
from app.lib.docs.graph_client import require_config
from app.lib.docs.review_access_window import acting_needs_window
from app.lib.docs.storage_location import dossiers_folder, faculty_storage_folder
from app.lib.docs.review_sharepoint_grant import (
    RETRY_AFTER_MINUTES,
    SHARE_ATTEMPT_CAP,
    is_temporary,
    push_grant,
    rejected_reason,
    retry_reason,
    stopped_reason,
)
from app.lib.people.names import full_name
from app.lib.people.review_type_label import resolved_target_rank
from app.repositories import review_folder_grants as grants
from app.repositories.people.faculty_repository import find_faculty_by_id
from app.repositories.people.storage_folder_repository import is_storage_folder_taken

logger = logging.getLogger("app")
NO_DOSSIER = "The review has no dossier to share. It will not be retried until the dossier exists."


def permissions_configured():
    try:
        require_config()
        return True
    except RuntimeError:
        return False


def _share_attempts(row):
    return int(row.get("share_attempts") or 0)


def _record_share_failure(row, emails, error):
    row["status"] = "revoking" if not emails else "failed"

    if not is_temporary(error):
        row["share_attempts"] = SHARE_ATTEMPT_CAP
        row["last_error"] = stopped_reason(error)
        return

    attempts = _share_attempts(row) + 1
    row["share_attempts"] = attempts
    row["last_error"] = retry_reason(error, attempts)


def _record_share_result(row, result):
    row["group_id"] = result["group_id"]
    row["folder_path"] = result["folder_path"]
    rejected = result.get("rejected") or []

    if rejected:
        row["status"] = "failed"
        row["share_attempts"] = SHARE_ATTEMPT_CAP
        row["last_error"] = rejected_reason(rejected)
        return

    row["status"] = result["status"]
    row["share_attempts"] = 0
    row["last_error"] = None


async def sync_review_access(review_id, should_reset_attempts=False):
    await grants.ensure(review_id)

    # Read after the claim, so a team change made before this sync started is included.
    async def apply(row):
        emails = await grants.open_member_emails(review_id)
        faculty = await grants.dossier_storage_folder(review_id)

        if should_reset_attempts:
            row["share_attempts"] = 0

        if emails and not faculty:
            row["status"] = "failed"
            row["share_attempts"] = SHARE_ATTEMPT_CAP
            row["last_error"] = NO_DOSSIER
            return

        if _share_attempts(row) >= SHARE_ATTEMPT_CAP:
            return

        try:
            folder, stale = await _grant_folders(faculty, row.get("folder_path"))
            result = await asyncio.to_thread(push_grant, emails, folder, (faculty or {}).get("email"), stale)
        except Exception as error:
            _record_share_failure(row, emails, error)
            _log_share_failure(review_id, error, row)
            return

        _record_share_result(row, result)

        if row["last_error"]:
            logger.warning("Review %s dossier share partly failed: %s", review_id, row["last_error"])

    await grants.claimed(review_id, apply)


async def _grant_folders(faculty, previous):
    """The dossier folder to share now, and the folder it was shared at before if that one is left over."""
    if not faculty:
        raise OSError("Could not share dossier")

    folder = dossiers_folder(await faculty_storage_folder(faculty["faculty_id"]))

    if not previous or previous.lower() == folder.lower():
        return folder, None

    # A folder that is now someone's own keeps its readers; their own sync manages them.
    if await is_storage_folder_taken(previous.split("/", 1)[0]):
        return folder, None

    return folder, previous


def _failure_detail(error):
    if isinstance(error, HttpError):
        return f"HTTP {error.status_code} {error}"

    return getattr(error, "raw", "") or str(error)


def _log_share_failure(review_id, error, row):
    outcome = "will retry" if _share_attempts(row) < SHARE_ATTEMPT_CAP else "stopped, needs Retry sharing"
    logger.warning(
        "Review %s dossier share failed (%s) %s",
        review_id,
        outcome,
        _failure_detail(error),
    )


async def review_access_worker():
    while True:
        try:
            if permissions_configured():
                for review_id, should_reset in await grants.due_reviews(SHARE_ATTEMPT_CAP, RETRY_AFTER_MINUTES):
                    try:
                        await sync_review_access(review_id, should_reset_attempts=should_reset)
                    except Exception:
                        logger.warning("Review dossier access will be retried.")
        except Exception:
            logger.warning("Review dossier access scan will be retried.")

        await asyncio.sleep(60)


async def require_review_access(req, faculty_id, review_id=None):
    """Staff see every dossier and faculty see their own. FET members see the reviews they are on
    while access is open, chairs their department and deans their division. Everyone else is refused.
    With review_id, a FET member must have an open window on that review, not just the candidate.
    """
    acting = acting_from_request(req)
    role_name = acting["role_name"]

    if acting["is_admin"] or role_name in STAFF_ROLES:
        return

    viewer_id = acting["faculty_id"]

    if viewer_id is not None and faculty_id is not None and int(viewer_id) == int(faculty_id):
        return

    if acting_needs_window(role_name, acting["is_admin"]):
        if await _window_open(viewer_id, role_name, faculty_id, review_id):
            return

        raise HttpError(403, "Your review access has ended")

    if is_office_role(role_name) and await _office_covers(viewer_id, faculty_id, role_name):
        return

    raise HttpError(403, "You do not have access to this dossier")


async def _window_open(viewer_id, role_name, faculty_id, review_id):
    if review_id is None:
        return faculty_id in await grants.open_review_faculty_ids(viewer_id, role_name)

    return int(review_id) in await grants.open_review_ids(viewer_id, role_name)


async def _office_covers(viewer_id, faculty_id, role_name):
    if viewer_id is None or faculty_id is None:
        return False

    viewer = await find_faculty_by_id(viewer_id)
    owner = await find_faculty_by_id(faculty_id)

    return office_covers_owner(viewer, owner, role_name)


RETRYABLE_STATUSES = frozenset(("failed", "revoking"))
ENDING_SOON_DAYS = 30
ACCESS_CATEGORIES = ("open", "shared", "awaiting-aa", "problem", "flagged", "ending-soon", "ended")


def _moment(value):
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

    return None


def _is_open(ends_at, now):
    moment = _moment(ends_at)

    if moment is None:
        return False

    return moment > now


def group_review_access(rows, now):
    reviews = {}

    for row in rows:
        review_id = row["review_id"]
        review = reviews.get(review_id)

        if review is None:
            review = {
                "reviewId": review_id,
                "candidateName": full_name(row.get("candidate_first"), row.get("candidate_last")),
                "reviewType": row.get("review_type"),
                "targetRank": resolved_target_rank(
                    row.get("review_type"),
                    row.get("target_rank"),
                    row.get("candidate_rank"),
                ),
                "sharePointStatus": row.get("status") or "not_started",
                "lastError": row.get("last_error"),
                "canRetry": row.get("status") in RETRYABLE_STATUSES,
                "aaStatus": row.get("aa_status"),
                "isAwaitingAa": row.get("is_aa_cleared") is False,
                "sentToProvostAt": row.get("at_changed_at") if row.get("at_forward") else None,
                "isOpenAfterProvost": False,
                "updatedAt": row.get("updated_at"),
                "members": [],
            }
            reviews[review_id] = review

        is_open = _is_open(row.get("access_ends_at"), now)
        review["members"].append({
            "name": full_name(row.get("member_first"), row.get("member_last")),
            "email": row.get("member_email"),
            "memberId": row.get("member_id"),
            "roleName": row.get("member_role"),
            "accessEndsAt": row.get("access_ends_at"),
            "isOpen": is_open,
        })

        if is_open and review["sentToProvostAt"] is not None:
            review["isOpenAfterProvost"] = True

    for review in reviews.values():
        review["categories"] = _categories(review, now)

    return list(reviews.values())


def _has_share_problem(review):
    return bool(review["lastError"]) or review["sharePointStatus"] in RETRYABLE_STATUSES


def _ends_soon(member, now):
    moment = _moment(member["accessEndsAt"])

    return member["isOpen"] and moment is not None and moment <= now + timedelta(days=ENDING_SOON_DAYS)


def _categories(review, now):
    members = review["members"]
    has_open = any(member["isOpen"] for member in members)
    checks = {
        "open": has_open,
        "shared": review["sharePointStatus"] == "active" and not review["isAwaitingAa"],
        "awaiting-aa": review["isAwaitingAa"],
        "problem": not review["isAwaitingAa"] and _has_share_problem(review),
        "flagged": review["isOpenAfterProvost"],
        "ending-soon": any(_ends_soon(member, now) for member in members),
        "ended": not has_open,
    }

    return [category for category, matches in checks.items() if matches]


def summarize_review_access(reviews):
    counts = {category: 0 for category in ACCESS_CATEGORIES}

    for review in reviews:
        for category in review["categories"]:
            counts[category] += 1

    return {"total": len(reviews), **counts}


