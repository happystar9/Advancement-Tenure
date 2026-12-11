from app.errors import HttpError
from app.lib.auth.acting import has_admin_role, role_for_session
from app.lib.auth.sessions import update_acting_context
from app.lib.request_ids import parse_positive_int
from app.repositories.dossiers.past_dossier_repository import find_past_dossier
from app.repositories.fet_forms.review_form_repository import (
    find_assignment_roles,
    find_review_form_context,
)
from app.repositories.people.faculty_repository import find_faculty_by_id
from app.repositories.people.staff_repository import find_staff_by_id


def _optional_id(body, key):
    if key not in body:
        return False, None

    value = body.get(key)

    if value is None or value == "":
        return True, None

    parsed = parse_positive_int(value)

    if not parsed:
        raise HttpError(400, "Invalid id")

    return True, parsed


async def _allow_faculty(identity, faculty_id):
    if faculty_id is None or faculty_id == identity.get("facultyId"):
        return

    if not has_admin_role(identity):
        raise HttpError(403, "You cannot act as that person")

    if await find_faculty_by_id(faculty_id) is None:
        raise HttpError(404, "Faculty not found")


async def _allow_staff(identity, staff_id):
    if staff_id is None or staff_id == identity.get("staffId"):
        return

    if not has_admin_role(identity):
        raise HttpError(403, "You cannot act as that person")

    if await find_staff_by_id(staff_id) is None:
        raise HttpError(404, "Staff not found")


def _same_person(left, right):
    return left is not None and right is not None and int(left) == int(right)


async def _allow_review(identity, review_id):
    if review_id is None:
        return

    review = await find_review_form_context(review_id)

    if review is None:
        raise HttpError(404, "Review not found")

    if has_admin_role(identity):
        return

    faculty_id = identity.get("facultyId")

    if _same_person(review["candidateId"], faculty_id):
        return

    if _same_person(review["chairId"], faculty_id) or _same_person(review["deanId"], faculty_id):
        return

    if faculty_id and await find_assignment_roles(review_id, faculty_id):
        return

    raise HttpError(403, "You cannot open that review")


async def _allow_dossier(identity, dossier_id, faculty_id):
    if dossier_id is None:
        return

    owner = faculty_id or identity.get("facultyId")

    if not owner or await find_past_dossier(owner, dossier_id) is None:
        raise HttpError(403, "You cannot open that dossier")


def _context_payload(identity):
    return {
        "activeRole": identity.get("activeRole"),
        "activeFacultyId": identity.get("activeFacultyId"),
        "activeStaffId": identity.get("activeStaffId"),
        "activeReviewId": identity.get("activeReviewId"),
        "activeDossierId": identity.get("activeDossierId"),
    }


async def save_acting_context(identity, session_id, body):
    updates = {}
    body = body if isinstance(body, dict) else {}

    if "role" in body:
        updates["active_role"] = role_for_session(identity, body.get("role"))

    faculty_present, faculty_id = _optional_id(body, "facultyId")
    staff_present, staff_id = _optional_id(body, "staffId")
    review_present, review_id = _optional_id(body, "reviewId")
    dossier_present, dossier_id = _optional_id(body, "dossierId")

    if faculty_present:
        await _allow_faculty(identity, faculty_id)
        updates["active_faculty_id"] = faculty_id

    if staff_present:
        await _allow_staff(identity, staff_id)
        updates["active_staff_id"] = staff_id

    if review_present:
        await _allow_review(identity, review_id)
        updates["active_review_id"] = review_id

    if dossier_present:
        owner = faculty_id if faculty_present else identity.get("activeFacultyId")
        await _allow_dossier(identity, dossier_id, owner)
        updates["active_dossier_id"] = dossier_id

    record = await update_acting_context(session_id, updates)

    if record is None:
        raise HttpError(401, "Authentication required")

    identity["activeRole"] = record.get("active_role")
    identity["activeFacultyId"] = record.get("active_faculty_id")
    identity["activeStaffId"] = record.get("active_staff_id")
    identity["activeReviewId"] = record.get("active_review_id")
    identity["activeDossierId"] = record.get("active_dossier_id")

    return _context_payload(identity)
