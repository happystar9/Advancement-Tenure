import re

from app.lib.auth.office_scope import OFFICE_ROLES, is_office_role
from app.lib.banner.banner_fields import comparable
from app.lib.request_ids import parse_positive_int
from app.lib.people.id_photo import id_photo_url
from app.lib.people.names import full_name

SCOPES = ("current", "revoked", "all")
NEW_STAFF = "new"
GRANT_KINDS = ("faculty", "staff", NEW_STAFF)
STAFF_EMAIL_LIMIT = 128
STAFF_NAME_LIMIT = 64
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PLACE_LIMIT = 148
ADMIN_EMAIL_DOMAIN = "@snow.edu"

STAFF_ACCESS_ROLES = ("atc", "provost", "president", "board_of_trustees", "admin")
ACCESS_ROLES = (*OFFICE_ROLES, *STAFF_ACCESS_ROLES)

ROLE_LABELS = {
    "department_chair": "Department Chair",
    "division_dean": "Division Dean",
    "atc": "A&T Committee",
    "provost": "Provost",
    "president": "President",
    "board_of_trustees": "Board of Trustees",
    "admin": "Admin",
}

BANNER_MATCHES = "matches"
BANNER_DIFFERS = "differs"
BANNER_NOT_PULLED = "not_pulled"


def parse_scope(value):
    return value if value in SCOPES else "current"


def _parse_place(value):
    if not isinstance(value, str):
        return ""

    return value.strip()


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def parse_new_staff(body):
    """A person added by hand who is in neither faculty nor staff. Returns (person, error)."""
    person = {
        "firstName": _text(body.get("firstName")),
        "lastName": _text(body.get("lastName")),
        "email": _text(body.get("email")).lower(),
    }

    if not person["firstName"] or not person["lastName"]:
        return None, "Enter a first and last name"

    if len(person["firstName"]) > STAFF_NAME_LIMIT or len(person["lastName"]) > STAFF_NAME_LIMIT:
        return None, f"Names can be at most {STAFF_NAME_LIMIT} characters"

    if not EMAIL_PATTERN.fullmatch(person["email"]):
        return None, "Enter a valid email address"

    if len(person["email"]) > STAFF_EMAIL_LIMIT:
        return None, f"Email can be at most {STAFF_EMAIL_LIMIT} characters"

    return person, None


def _grant_target_error(role_name, kind, person_id):
    if kind not in GRANT_KINDS:
        return "Send a kind (faculty, staff or new)"

    if kind != NEW_STAFF and not person_id:
        return "Send the id of the person to grant"

    if is_office_role(role_name) and kind != "faculty":
        return "Only faculty can be a chair or a dean"

    return None


def parse_grant_body(body):
    """Returns ({role, kind, personId, place, newStaff}, None) or (None, error)."""
    body = body if isinstance(body, dict) else {}
    role_name = body.get("role")
    kind = body.get("kind")
    person_id = parse_positive_int(body.get("id"))
    place = _parse_place(body.get("place"))
    new_staff = None

    if role_name not in ACCESS_ROLES:
        return None, "Pick a role to grant"

    target_error = _grant_target_error(role_name, kind, person_id)

    if target_error:
        return None, target_error

    if kind == NEW_STAFF:
        new_staff, error = parse_new_staff(body)

        if error:
            return None, error

    if is_office_role(role_name) and not place:
        return None, "Pick a department or division"

    if len(place) > PLACE_LIMIT:
        return None, "That department or division name is too long"

    grant = {"role": role_name, "kind": kind, "personId": person_id, "place": place, "newStaff": new_staff}

    return grant, None


def admin_email_error(role_name, email):
    """Admins get edit access to the app's SharePoint files, so only college accounts may be admins."""
    if role_name != "admin":
        return None

    if str(email or "").strip().lower().endswith(ADMIN_EMAIL_DOMAIN):
        return None

    return f"Admin access can only go to a {ADMIN_EMAIL_DOMAIN} email"


def parse_revoke_body(body):
    """Returns ({role, id}, None) or (None, error). id is a staff id, or a faculty_office id for offices."""
    body = body if isinstance(body, dict) else {}
    role_name = body.get("role")
    grant_id = parse_positive_int(body.get("id"))

    if role_name not in ACCESS_ROLES or not grant_id:
        return None, "Send a role and an id"

    return {"role": role_name, "id": grant_id}, None


def parse_match_banner_body(body):
    body = body if isinstance(body, dict) else {}
    role_name = body.get("role")
    faculty_id = parse_positive_int(body.get("facultyId"))

    if not is_office_role(role_name) or not faculty_id:
        return None, "Send a chair or dean role and a faculty id"

    return {"role": role_name, "facultyId": faculty_id}, None


def revoke_error(role_name, staff_id, revoked_by, active_ids):
    """Returns (status, message) when the revoke must not happen, else None."""
    label = ROLE_LABELS[role_name]

    if staff_id not in active_ids:
        return 404, f"That person does not have {label} access"

    if role_name != "admin":
        return None

    if staff_id == revoked_by:
        return 409, "You cannot revoke your own admin access"

    if len(active_ids) <= 1:
        return 409, "The last admin cannot be revoked"

    return None


def banner_places(value):
    if not value:
        return set()

    return {place.strip() for place in value.split(";") if place.strip()}


def office_banner_status(last_banner_value, place, is_active):
    """Whether this chair or dean row agrees with what Banner last sent for the person."""
    if last_banner_value is None:
        return BANNER_NOT_PULLED

    is_in_banner = comparable("", place) in banner_places(last_banner_value)

    return BANNER_MATCHES if is_in_banner == is_active else BANNER_DIFFERS


def person_name(row):
    return full_name(row.get("first_name"), row.get("last_name"))


def _office_banner(row, is_active):
    if row["source"] != "office":
        return None

    last = row.get("banner_value")

    return {
        "status": office_banner_status(last, row["place"], is_active),
        "value": last or "",
        "ourValue": row.get("our_value") or "",
        "hasOpenConflict": bool(row.get("has_open_conflict")),
    }


def to_access_row(row, viewer_staff_id, kept_roles):
    is_active = row["revoked_at"] is None
    role_name = row["role_name"]

    return {
        "id": f"{row['source']}-{row['grant_id']}",
        "source": row["source"],
        "grantId": row["grant_id"],
        "role": role_name,
        "roleLabel": ROLE_LABELS.get(role_name, role_name),
        "place": row.get("place") or "",
        "staffId": row.get("staff_id"),
        "facultyId": row.get("faculty_id"),
        "name": person_name(row),
        "email": row["email"],
        "department": row.get("department") or "",
        "photoUrl": id_photo_url(row.get("badger_id")),
        "isActive": is_active,
        "status": "Active" if is_active else "Revoked",
        "grantedAt": row["granted_at"],
        "grantedBy": row.get("granted_by") or "",
        "revokedAt": row["revoked_at"],
        "revokedBy": row.get("revoked_by") or "",
        "isSelf": row.get("staff_id") is not None and row.get("staff_id") == viewer_staff_id,
        "keptRoles": kept_roles,
        "banner": _office_banner(row, is_active),
    }


def to_candidate(row):
    return {
        "id": f"{row['kind']}-{row['id']}",
        "kind": row["kind"],
        "personId": row["id"],
        "name": person_name(row),
        "email": row["email"],
        "department": row["detail"] or "Staff",
        "division": row.get("division") or "",
        "bannerChair": row.get("banner_chair"),
        "bannerDean": row.get("banner_dean"),
    }
