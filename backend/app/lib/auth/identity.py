import contextvars

from app.errors import HttpError
from app.lib.auth.config import load_oidc_config
from app.lib.auth.roles import ends_faculty, landing_path, ordered_roles
from app.lib.people.names import full_name
from app.repositories.people.faculty_repository import (
    find_faculty_assignment_roles,
    find_faculty_by_email,
    find_faculty_office_roles,
)
from app.repositories.people.staff_repository import find_staff_by_email

NO_ROLES_MESSAGE = "You don't have access to this app. Contact an administrator."
LEFT_MESSAGE = "Your faculty access ended when you left the college. Contact an administrator if this is wrong."


def claim_email(claims, email_claim):
    value = claims.get(email_claim) if claims else None

    if isinstance(value, str):
        return value.strip()

    return ""


def person_name(person):
    if not person:
        return None

    return full_name(person.get("firstName"), person.get("lastName"), None)


async def allowed_roles_for(faculty, staff):
    names = []
    staff_role_names = (staff or {}).get("roleNames") or []

    if faculty and not ends_faculty(staff_role_names):
        names.append("faculty_member")
        names.extend(await find_faculty_office_roles(faculty.get("id")))
        names.extend(await find_faculty_assignment_roles(faculty.get("id")))

    if staff:
        names.extend(staff.get("roleNames") or [])

    return ordered_roles(names)


async def identity_from_claims(claims):
    config = load_oidc_config()
    email = claim_email(claims, config["email_claim"])

    if not email:
        raise HttpError(403, "Your account is not provisioned")

    faculty = await find_faculty_by_email(email)
    staff = await find_staff_by_email(email)
    has_left = bool(faculty and faculty.get("leftOn"))

    # Someone who left keeps only the staff access they still hold.
    if has_left:
        faculty = None

    if faculty is None and staff is None:
        raise HttpError(403, LEFT_MESSAGE if has_left else "Your account is not provisioned")

    if staff and not staff.get("roleNames"):
        staff = None

    if staff and ends_faculty(staff.get("roleNames")):
        faculty = None

    allowed_roles = await allowed_roles_for(faculty, staff)

    if not allowed_roles:
        raise HttpError(403, LEFT_MESSAGE if has_left else NO_ROLES_MESSAGE)

    identity = {
        "email": email,
        "facultyId": faculty.get("id") if faculty else None,
        "staffId": staff.get("id") if staff else None,
        "firstName": (faculty or staff or {}).get("firstName"),
        "lastName": (faculty or staff or {}).get("lastName"),
        "personName": person_name(faculty) or person_name(staff),
        "department": faculty.get("department") if faculty else None,
        "division": faculty.get("division") if faculty else None,
        "officeName": faculty.get("officeName") if faculty else None,
        "rank": faculty.get("rank") if faculty else None,
        "trainingCompleted": faculty.get("trainingCompleted") if faculty else False,
        "allowedRoles": allowed_roles,
        "faculty": faculty,
        "staff": staff,
    }
    identity["landingPath"] = landing_path(identity)

    return identity


_identity = contextvars.ContextVar("oidc_identity", default=None)


def set_identity(identity):
    return _identity.set(identity)


def reset_identity(token):
    _identity.reset(token)


def current_identity():
    return _identity.get()


def identity_from_request(req):
    if req is not None and getattr(req, "identity", None) is not None:
        return req.identity

    return current_identity()
