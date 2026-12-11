from app.errors import HttpError
from app.lib.admin.admin_access import (
    ROLE_LABELS,
    STAFF_ACCESS_ROLES,
    parse_grant_body,
    parse_match_banner_body,
    parse_revoke_body,
    parse_scope,
    to_access_row,
    to_candidate,
)
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_acting_admin
from app.lib.auth.office_scope import is_office_role
from app.lib.auth.identity import allowed_roles_for
from app.lib.docs.admin_sharepoint_access import queue_admin_sharepoint_sync
from app.repositories.admin.admin_access_repository import (
    find_access_candidates,
    find_access_places,
    find_access_rows,
    find_staff_name,
    grant_staff_role,
    revoke_staff_role,
)
from app.repositories.admin.office_access_repository import (
    end_office,
    find_faculty_name,
    grant_office,
    match_office_to_banner,
)
from app.repositories.people.faculty_repository import find_faculty_office_roles


async def roles_kept_after_revoke(row):
    if row["revoked_at"] is not None:
        return []

    faculty = {"id": row["faculty_id"]} if row["faculty_id"] else None
    roles = await allowed_roles_for(faculty, {"roleNames": row["staff_role_names"]})
    role_name = row["role_name"]

    if row["source"] == "office" and row["faculty_id"]:
        offices = await find_faculty_office_roles(row["faculty_id"])

        if offices.count(role_name) > 1:
            return roles

    return [role for role in roles if role != role_name]


async def handle_get_access(req):
    identity = require_acting_admin(req)
    rows = await find_access_rows(parse_scope(req.query.get("scope")), STAFF_ACCESS_ROLES)
    viewer_staff_id = identity.get("staffId")
    access = [
        to_access_row(row, viewer_staff_id, await roles_kept_after_revoke(row))
        for row in rows
    ]

    return {"status": 200, "json": {"access": access}}


async def handle_get_access_candidates(req):
    require_acting_admin(req)
    rows = await find_access_candidates()

    return {"status": 200, "json": {"candidates": [to_candidate(row) for row in rows]}}


async def handle_get_access_places(req):
    require_acting_admin(req)

    return {"status": 200, "json": await find_access_places()}


def _viewer_staff_id(identity):
    staff_id = identity.get("staffId")

    if not staff_id:
        raise HttpError(403, "Only an academic affairs admin can do that")

    return staff_id


def _office_title(role_name, place):
    return f"{ROLE_LABELS[role_name]} of {place}" if place else ROLE_LABELS[role_name]


async def _grant_office(req, grant, staff_id):
    role_name = grant["role"]
    faculty_id = grant["personId"]
    changed = await grant_office(faculty_id, role_name, grant["place"], staff_id)
    name = await find_faculty_name(faculty_id) or "a faculty member"

    await record_audit(req, {
        "action": "add",
        "tableName": "faculty_office",
        "rowId": faculty_id,
        "summary": f"Made {name} {_office_title(role_name, grant['place'])}",
        "details": {"facultyId": faculty_id, "role": role_name, "place": grant["place"], "changedFacultyIds": changed},
    })

    return {"facultyId": faculty_id}


async def _grant_staff_role(req, grant, staff_id):
    role_name = grant["role"]
    granted_staff_id = await grant_staff_role(
        grant["kind"], grant["personId"], role_name, staff_id, grant["newStaff"],
    )

    if role_name == "admin":
        queue_admin_sharepoint_sync()

    name = await find_staff_name(granted_staff_id) or "a staff member"

    await record_audit(req, {
        "action": "add",
        "tableName": "staff_role",
        "rowId": granted_staff_id,
        "summary": f"Granted {ROLE_LABELS[role_name]} access to {name}",
        "details": {
            "staffId": granted_staff_id,
            "role": role_name,
            "kind": grant["kind"],
            "personId": grant["personId"],
            "newStaff": grant["newStaff"],
        },
    })

    return {"staffId": granted_staff_id}


async def handle_post_access_grant(req):
    staff_id = _viewer_staff_id(require_acting_admin(req))
    grant, error = parse_grant_body(req.body)

    if grant is None:
        raise HttpError(400, error or "Send a role, a kind and an id")

    if is_office_role(grant["role"]):
        return {"status": 200, "json": await _grant_office(req, grant, staff_id)}

    return {"status": 200, "json": await _grant_staff_role(req, grant, staff_id)}


async def _revoke_office(req, role_name, office_id, staff_id):
    faculty_id = await end_office(office_id, role_name, staff_id)
    name = await find_faculty_name(faculty_id) or "a faculty member"

    await record_audit(req, {
        "action": "remove",
        "tableName": "faculty_office",
        "rowId": office_id,
        "summary": f"Ended {name}'s {ROLE_LABELS[role_name]} office",
        "details": {"facultyId": faculty_id, "role": role_name, "officeId": office_id},
    })


async def _revoke_staff_role(req, role_name, revoked_staff_id, staff_id):
    await revoke_staff_role(revoked_staff_id, role_name, staff_id)

    if role_name == "admin":
        queue_admin_sharepoint_sync()

    name = await find_staff_name(revoked_staff_id) or "a staff member"

    await record_audit(req, {
        "action": "remove",
        "tableName": "staff_role",
        "rowId": revoked_staff_id,
        "summary": f"Revoked {ROLE_LABELS[role_name]} access from {name}",
        "details": {"staffId": revoked_staff_id, "role": role_name},
    })


async def handle_post_access_revoke(req):
    staff_id = _viewer_staff_id(require_acting_admin(req))
    revoke, error = parse_revoke_body(req.body)

    if revoke is None:
        raise HttpError(400, error or "Send a role and an id")

    if is_office_role(revoke["role"]):
        await _revoke_office(req, revoke["role"], revoke["id"], staff_id)
    else:
        await _revoke_staff_role(req, revoke["role"], revoke["id"], staff_id)

    return {"status": 200, "json": {"id": revoke["id"]}}


async def handle_post_access_match_banner(req):
    staff_id = _viewer_staff_id(require_acting_admin(req))
    match, error = parse_match_banner_body(req.body)

    if match is None:
        raise HttpError(400, error or "Send a chair or dean role and a faculty id")

    role_name = match["role"]
    faculty_id = match["facultyId"]
    banner_value = await match_office_to_banner(faculty_id, role_name, staff_id)
    name = await find_faculty_name(faculty_id) or "a faculty member"

    await record_audit(req, {
        "action": "edit",
        "tableName": "faculty_office",
        "rowId": faculty_id,
        "summary": f"Matched {name}'s {ROLE_LABELS[role_name]} office to Banner",
        "details": {"facultyId": faculty_id, "role": role_name, "bannerValue": banner_value},
    })

    return {"status": 200, "json": {"facultyId": faculty_id, "bannerValue": banner_value}}
