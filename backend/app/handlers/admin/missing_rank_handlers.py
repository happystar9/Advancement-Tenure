from app.errors import HttpError
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request, require_acting_admin
from app.lib.banner.faculty_overrides import (
    RANK_CHOICES,
    missing_rank_view,
    parse_rank_body,
)
from app.repositories.banner.faculty_override_repository import (
    find_missing_rank_faculty,
    set_custom_rank,
)


async def handle_get_missing_rank(req):
    require_acting_admin(req)
    rows = await find_missing_rank_faculty()

    return {
        "status": 200,
        "json": {"people": [missing_rank_view(row) for row in rows], "rankChoices": list(RANK_CHOICES)},
    }


async def handle_post_missing_rank(req):
    require_acting_admin(req)
    staff_id = acting_from_request(req).get("staff_id")
    choice, error = parse_rank_body(req.body)

    if choice is None:
        raise HttpError(400, error or "Send a facultyId, rank, and rankStartedOn")

    faculty_id = choice["faculty_id"]
    rank = choice["rank"]
    started_on = choice["rank_started_on"].isoformat()
    await set_custom_rank(faculty_id, rank, choice["rank_started_on"], staff_id)
    await record_audit(req, {
        "action": "edit",
        "tableName": "faculty",
        "rowId": faculty_id,
        "summary": f"Set rank to {rank} since {started_on} from the missing rank list",
        "details": {"facultyId": faculty_id, "rank": rank, "rankStartedOn": started_on},
    })

    return {"status": 200, "json": {"facultyId": faculty_id, "rank": rank, "rankStartedOn": started_on}}
