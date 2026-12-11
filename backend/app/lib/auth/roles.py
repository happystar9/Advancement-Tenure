from app.repositories.roles.role_repository import find_role_by_name

ROLE_ORDER = (
    "faculty_member",
    "department_chair",
    "division_dean",
    "fet_lead",
    "fet_member",
    "admin",
    "provost",
    "president",
    "atc",
    "board_of_trustees",
)

STAFF_ROLES = frozenset(
    ("admin", "provost", "president", "atc", "board_of_trustees")
)

# Holding one of these makes someone administration, not faculty, even if they still have a faculty record.
FACULTY_ENDING_ROLES = frozenset(("president", "provost"))


def ends_faculty(staff_role_names):
    return any(name in FACULTY_ENDING_ROLES for name in staff_role_names or [])


def ordered_roles(role_names):
    unique = {name for name in role_names if name}
    ordered = [name for name in ROLE_ORDER if name in unique]
    extra = sorted(unique.difference(ROLE_ORDER))

    return ordered + extra


def default_role(allowed_roles):
    if not allowed_roles:
        return None

    return allowed_roles[0]


def landing_path(identity):
    roles = identity.get("allowedRoles") or []
    role_name = default_role(roles)
    faculty_id = identity.get("facultyId")

    if not role_name:
        return "/login"

    if role_name == "faculty_member" and faculty_id:
        return "/facultylandingpage"

    return "/home"


async def is_staff_role(role_name):
    role = await find_role_by_name(role_name)

    return bool(role and role.get("isStaff"))


FET_ROLES = frozenset(("fet_lead", "fet_member"))


def uses_review_assignment_role(role_name):
    return role_name in FET_ROLES
