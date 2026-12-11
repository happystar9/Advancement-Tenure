from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.auth.acting_context import save_acting_context
from app.lib.auth.identity import identity_from_request


def me_payload(identity, acting=None):
    return {
        "email": identity.get("email"),
        "facultyId": identity.get("facultyId"),
        "staffId": identity.get("staffId"),
        "firstName": identity.get("firstName"),
        "lastName": identity.get("lastName"),
        "personName": identity.get("personName"),
        "department": identity.get("department"),
        "division": identity.get("division"),
        "officeName": identity.get("officeName"),
        "rank": identity.get("rank"),
        "trainingCompleted": identity.get("trainingCompleted"),
        "allowedRoles": identity.get("allowedRoles") or [],
        "landingPath": identity.get("landingPath"),
        "actingRole": None if acting is None else acting.get("role_name"),
        **context_fields(identity, acting),
    }


async def handle_get_me(req):
    identity = identity_from_request(req)

    if identity is None:
        raise HttpError(401, "Authentication required")

    acting = acting_from_request(req)

    return {"status": 200, "json": me_payload(identity, acting)}


def context_fields(identity, acting):
    return {
        "activeRole": None if acting is None else acting.get("role_name"),
        "activeFacultyId": None if acting is None else acting.get("faculty_id"),
        "activeStaffId": None if acting is None else acting.get("staff_id"),
        "activeReviewId": None if identity is None else identity.get("activeReviewId"),
        "activeDossierId": None if identity is None else identity.get("activeDossierId"),
    }


async def handle_post_role(req):
    identity = identity_from_request(req)

    if identity is None:
        raise HttpError(401, "Authentication required")

    await save_acting_context(identity, req.session_id, req.body)
    acting = acting_from_request(req)

    return {"status": 200, "json": context_fields(identity, acting)}
