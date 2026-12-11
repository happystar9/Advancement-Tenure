from app.lib.audit.request_actor import (
    build_audit_entry,
    find_masquerade_target,
    resolve_request_actor,
)
from app.lib.auth.acting import acting_from_request
from app.lib.auth.identity import identity_from_request
from app.repositories.admin.audit_log_repository import insert_audit_log


async def record_audit(req, entry):
    actor = await resolve_request_actor(req)
    identity = identity_from_request(req)

    if identity is not None:
        acting_as = await find_masquerade_target(identity, acting_from_request(req))
        actor = {**actor, "actingAs": acting_as} if acting_as else actor

    await insert_audit_log(build_audit_entry(actor, entry))

    return actor


async def record_system_audit(person_name, entry):
    """Audits work the app did on its own, with no signed-in person behind it. The
    entry is not flagged unusual: a scheduled job running at night is expected.
    """
    await insert_audit_log({
        "staffId": None,
        "facultyId": None,
        "roleId": None,
        "personName": person_name,
        "action": entry.get("action"),
        "tableName": entry.get("tableName"),
        "rowId": entry.get("rowId"),
        "summary": entry.get("summary"),
        "details": entry.get("details"),
        "isUnusual": False,
        "unusualReasons": [],
    })
