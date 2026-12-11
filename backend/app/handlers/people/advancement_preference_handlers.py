from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary
from app.lib.audit.record_audit import record_audit
from app.lib.people.advancement_preference import require_own_faculty
from app.repositories.people.advancement_preference_repository import (
    find_advancement_preference,
    save_advancement_preference,
)


async def handle_get_advancement_preference(req):
    faculty_id = await require_own_faculty(req)
    preference = await find_advancement_preference(faculty_id)
    if preference is None:
        raise HttpError(404, "Faculty not found")
    return {"status": 200, "json": preference}


async def handle_put_advancement_preference(req):
    faculty_id = await require_own_faculty(req)
    body = req.body if isinstance(req.body, dict) else {}
    wants_advancement = body.get("wantsAdvancement")
    if not isinstance(wants_advancement, bool):
        raise HttpError(400, "wantsAdvancement must be a boolean")

    preference = await save_advancement_preference(faculty_id, wants_advancement)
    verb = "opted in to apply for rank advancement" if wants_advancement else "chose not to apply for rank advancement"
    await record_audit(req, {
        "action": "edit", "tableName": "faculty", "rowId": faculty_id,
        "summary": lambda actor: action_summary(actor, verb),
        "details": {"wantsAdvancement": wants_advancement},
    })
    return {"status": 200, "json": preference}
