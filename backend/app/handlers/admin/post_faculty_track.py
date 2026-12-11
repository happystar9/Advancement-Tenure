from app.errors import HttpError
from app.lib.audit.audit_summary import possessive
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request, require_acting_admin
from app.lib.banner.faculty_overrides import parse_track_body
from app.lib.table.table_format import person_name
from app.repositories.banner.faculty_override_repository import set_custom_track


async def handle_post_faculty_track(req):
    require_acting_admin(req)
    staff_id = acting_from_request(req).get("staff_id")
    choice, error = parse_track_body(req.body)

    if choice is None:
        raise HttpError(400, error or "Send a facultyId and tenureStatus")

    faculty_id = choice["faculty_id"]
    tenure_status = choice["tenure_status"]
    before = await set_custom_track(faculty_id, tenure_status, staff_id)
    name = person_name(before.get("first_name"), before.get("last_name"))

    await record_audit(req, {
        "action": "edit",
        "tableName": "faculty",
        "rowId": faculty_id,
        "summary": f"Set {possessive(name)} track to {tenure_status} from Banner conflicts",
        "details": {"facultyId": faculty_id, "from": before.get("tenure_status"), "tenureStatus": tenure_status},
    })

    return {"status": 200, "json": {"facultyId": faculty_id, "tenureStatus": tenure_status}}
