from app.errors import HttpError
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request, require_acting_admin
from app.lib.banner.banner_conflicts import ADD, conflict_list, parse_resolve_body
from app.lib.banner.faculty_overrides import TRACK_CHOICES, parse_track_overrides
from app.repositories.banner.banner_conflict_repository import (
    find_conflict_summary,
    find_conflicts,
    resolve_conflict,
)


async def handle_get_banner_conflicts(req):
    require_acting_admin(req)
    status = "ignored" if req.query.get("status") == "ignored" else "open"
    rows = await find_conflicts(status)

    return {
        "status": 200,
        "json": {
            "conflicts": conflict_list(rows),
            "summary": await find_conflict_summary(),
            "trackChoices": list(TRACK_CHOICES),
        },
    }


async def handle_get_banner_conflict_summary(req):
    require_acting_admin(req)

    return {"status": 200, "json": await find_conflict_summary()}


CHOICE_WORDS = {
    "use_banner": "used Banner's value for",
    "keep_ours": "kept our value for",
    "add": "added",
    "same_person": "linked",
    "ignore": "ignored",
    "restore": "restored",
}


def _summary(choice, count):
    noun = "conflict" if count == 1 else "conflicts"

    return f"Banner conflicts: {CHOICE_WORDS[choice]} {count} {noun}"


async def handle_post_banner_conflicts_resolve(req):
    require_acting_admin(req)
    staff_id = acting_from_request(req).get("staff_id")
    ids, choice, error = parse_resolve_body(req.body)
    tracks, track_error = parse_track_overrides(req.body)

    if error or not ids or tracks is None:
        raise HttpError(400, error or track_error or "Send ids and a choice")

    if choice != ADD:
        tracks = {}

    resolved_ids = []
    failed = []

    for conflict_id in ids:
        try:
            await resolve_conflict(conflict_id, choice, staff_id, tracks.get(conflict_id))
            resolved_ids.append(conflict_id)
        except HttpError as failure:
            failed.append({"id": conflict_id, "error": str(failure)})

    if resolved_ids:
        await record_audit(req, {
            "action": "edit",
            "tableName": "faculty",
            "summary": _summary(choice, len(resolved_ids)),
            "details": {
            "choice": choice,
            "conflictIds": resolved_ids,
            "failed": failed,
            "tracks": {str(key): value for key, value in tracks.items() if key in resolved_ids},
        },
        })

    return {"status": 200, "json": {"resolvedIds": resolved_ids, "failed": failed}}
