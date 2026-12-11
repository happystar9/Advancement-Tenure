from app.errors import HttpError
from app.lib.auth.identity import identity_from_request
from app.lib.auth.roles import ROLE_ORDER, STAFF_ROLES, default_role
from app.repositories.people.staff_repository import find_staff_by_id


def has_admin_role(identity):
    if not identity:
        return False

    return "admin" in (identity.get("allowedRoles") or [])


def require_admin_session(req):
    identity = identity_from_request(req)

    if identity is None or not has_admin_role(identity):
        raise HttpError(403, "Only an academic affairs admin can do that")

    return identity


# An admin keeps admin access in any of their own roles. Acting as another person turns it
# off, so they see only what that person can.
def require_acting_admin(req):
    identity = require_admin_session(req)

    if not acting_from_request(req)["is_admin"]:
        raise HttpError(403, "Switch back to admin to do that")

    return identity


def stored_role(identity):
    role_name = identity.get("activeRole") if identity else None

    if not isinstance(role_name, str):
        return ""

    return role_name.strip()


def _stored_id(identity, key):
    value = identity.get(key) if identity else None

    if isinstance(value, bool) or not isinstance(value, int):
        return None

    if value < 1:
        return None

    return value


def _other_id(identity, active_key, own_key):
    value = _stored_id(identity, active_key)

    if value is None or value == identity.get(own_key):
        return None

    return value


def role_for_session(identity, role_name):
    if not isinstance(role_name, str) or role_name not in ROLE_ORDER:
        raise HttpError(400, "Unknown role")

    if has_admin_role(identity):
        return role_name

    if role_name not in (identity.get("allowedRoles") or []):
        raise HttpError(403, "You cannot act as that role")

    return role_name


def _admin_acting(identity, _req):
    role_name = stored_role(identity)

    if role_name not in ROLE_ORDER:
        role_name = "admin"

    other_faculty_id = _other_id(identity, "activeFacultyId", "facultyId")
    other_staff_id = _other_id(identity, "activeStaffId", "staffId")
    is_other_staff_role = other_staff_id and role_name in STAFF_ROLES

    # Someone who is both faculty and staff is masqueraded with both records, like their own login.
    if role_name != "admin" and (other_faculty_id or is_other_staff_role):
        return {
            "faculty_id": other_faculty_id,
            "staff_id": other_staff_id,
            "role_name": role_name,
            "is_admin": False,
        }

    return {
        "faculty_id": identity.get("facultyId"),
        "staff_id": identity.get("staffId"),
        "role_name": role_name if role_name in (identity.get("allowedRoles") or []) else "admin",
        "is_admin": True,
    }


def acting_from_request(req):
    identity = identity_from_request(req)

    if identity is None:
        return {
            "faculty_id": None,
            "staff_id": None,
            "role_name": "",
            "is_admin": False,
        }

    if has_admin_role(identity):
        return _admin_acting(identity, req)

    allowed = identity.get("allowedRoles") or []
    requested = stored_role(identity)

    if requested not in allowed:
        requested = ""

    return {
        "faculty_id": identity.get("facultyId"),
        "staff_id": identity.get("staffId"),
        "role_name": requested or default_role(allowed) or "",
        "is_admin": False,
    }


async def require_staff_actor(req, role_name, message):
    acting = acting_from_request(req)

    if acting["role_name"] != role_name:
        raise HttpError(403, message)

    staff = await find_staff_by_id(acting["staff_id"])

    if not staff or role_name not in staff.get("roleNames", []):
        raise HttpError(403, message)

    return staff


