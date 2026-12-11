from app.lib.audit.audit_labels import find_unusual_reasons
from app.lib.auth.acting import has_admin_role
from app.lib.auth.identity import identity_from_request
from app.lib.people.names import full_name
from app.repositories.people.faculty_repository import find_faculty_by_id
from app.repositories.people.staff_repository import find_staff_by_id
from app.repositories.roles.role_repository import find_role_id_by_name


def to_person_name(person):
    if person is None:
        return "Unknown"

    return full_name(person.get("firstName"), person.get("lastName"), "Unknown")


def unknown_actor(role_name):
    return {
        "staffId": None,
        "facultyId": None,
        "personName": "Unknown",
        "roleName": role_name or None,
        "isUnusual": True,
    }


def actor_from_people(*, faculty_id, staff_id, role_name, faculty, staff):
    if faculty_id and staff_id:
        return unknown_actor(role_name)

    if faculty_id:
        if faculty is None:
            return unknown_actor(role_name)

        return {
            "staffId": None,
            "facultyId": faculty.get("id"),
            "personName": to_person_name(faculty),
            "roleName": role_name or faculty.get("roleName"),
            "isUnusual": False,
        }

    if staff_id:
        if staff is None:
            return unknown_actor(role_name)

        return {
            "staffId": staff.get("id"),
            "facultyId": None,
            "personName": to_person_name(staff),
            "roleName": role_name or staff.get("roleName"),
            "isUnusual": False,
        }

    return unknown_actor(role_name)


def details_with_acting_as(details, acting_as):
    if not acting_as:
        return details

    base = details if isinstance(details, dict) else ({} if details is None else {"value": details})

    return {**base, "actingAs": acting_as}


def build_audit_entry(actor, entry, moment=None):
    summary = entry.get("summary")

    if callable(summary):
        summary = summary(actor)

    reasons = find_unusual_reasons(actor, entry, moment)

    return {
        "staffId": actor.get("staffId"),
        "facultyId": actor.get("facultyId"),
        "roleId": actor.get("roleId"),
        "personName": actor.get("personName"),
        "action": entry.get("action"),
        "tableName": entry.get("tableName"),
        "rowId": entry.get("rowId"),
        "summary": summary,
        "details": details_with_acting_as(entry.get("details"), actor.get("actingAs")),
        "isUnusual": bool(entry.get("isUnusual") or reasons),
        "unusualReasons": reasons,
    }


async def actor_from_identity(identity):
    faculty_id = identity.get("facultyId")
    staff_id = identity.get("staffId")
    faculty = identity.get("faculty")
    staff = identity.get("staff")
    role_name = "admin" if "admin" in (identity.get("allowedRoles") or []) else None

    if role_name is None:
        allowed = identity.get("allowedRoles") or []
        role_name = allowed[0] if allowed else None

    actor = actor_from_people(
        faculty_id=faculty_id if not staff_id else None,
        staff_id=staff_id if staff_id else None,
        role_name=role_name,
        faculty=faculty,
        staff=staff,
    )
    role_id = await find_role_id_by_name(actor.get("roleName"))

    return {**actor, "roleId": role_id}


# The actor always comes from the signed-in session. With no session the entry is Unknown and flagged unusual.
async def resolve_request_actor(req):
    identity = identity_from_request(req)

    if identity is None:
        return {**unknown_actor(None), "roleId": None}

    return await actor_from_identity(identity)


def is_masquerading(identity, acting):
    return has_admin_role(identity) and not acting.get("is_admin")


async def find_masquerade_target(identity, acting):
    if not is_masquerading(identity, acting):
        return None

    faculty_id = acting.get("faculty_id")
    staff_id = acting.get("staff_id")
    person = await find_faculty_by_id(faculty_id) if faculty_id else await find_staff_by_id(staff_id)

    return {
        "facultyId": faculty_id,
        "staffId": staff_id,
        "roleName": acting.get("role_name"),
        "personName": to_person_name(person),
    }
