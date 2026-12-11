import re

from app.errors import HttpError
from app.lib.js_values import parse_js_date, to_iso_date
from app.lib.request_ids import parse_positive_int
from app.lib.people.tenure_status import is_reviewed_faculty, is_tenured
from app.lib.table.table_status import is_adjunct
from app.lib.review_types import FET_REVIEW_TYPES
from app.repositories.people.faculty_pool_repository import find_faculty_records_by_ids
from app.repositories.people.faculty_repository import find_faculty_by_id
from app.repositories.people.staff_repository import find_staff_by_id


def parse_member_ids(value):
    if not isinstance(value, list):
        return []

    result = []

    for item in value:
        parsed = parse_positive_int(item)

        if parsed and parsed not in result:
            result.append(parsed)

    return result


def parse_due_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None

    parsed = parse_js_date(f"{value}T00:00:00Z")

    if parsed is None or to_iso_date(parsed) != value:
        return None

    return value


def parse_review_type(value):
    if not isinstance(value, str):
        return "advancement"

    review_type = value.strip().lower().replace("-", "_").replace(" ", "_")

    return review_type if review_type in FET_REVIEW_TYPES else None


# A new team needs three members; an admin or dean editing a team can take it down to two.
CREATE_MIN_MEMBERS = 3
EDIT_MIN_MEMBERS = 2


def validate_fet_assignment(*, candidate_id, candidate_division, lead, members, due_date, min_members=1):
    if not due_date:
        return "A due date is required"

    if lead is None:
        return "A FET lead is required"

    if not is_tenured(lead.get("tenureStatus")):
        return "FET lead must be tenured"

    if not candidate_division or lead.get("division") != candidate_division:
        return "FET lead must be from the candidate's division"

    if lead.get("isAtcMember"):
        return "An A&T committee member cannot be the FET lead"

    if len(members) < 1:
        return "Select at least one team member"

    if len(members) < min_members:
        return f"A FET needs at least {min_members} members"

    if not any(member.get("id") == lead.get("id") for member in members):
        return "The lead must be one of the selected team members"

    departed = next((member for member in members if member.get("leftOn")), None)

    if departed:
        return f"{departed.get('name')} has left the college. Replace them on the team"

    if not all(is_reviewed_faculty(member) for member in members):
        return "FET members must be tenured or tenure-track faculty"

    if any(member.get("id") == candidate_id for member in members):
        return "The faculty under review cannot serve on their own FET"

    return None


def read_assignment(body):
    body = body if body is not None else {}

    faculty_id = parse_positive_int(body.get("facultyId") if isinstance(body, dict) else None)
    review_id = parse_positive_int(body.get("reviewId") if isinstance(body, dict) else None)
    lead_id = parse_positive_int(body.get("leadId") if isinstance(body, dict) else None)
    member_ids = parse_member_ids(body.get("memberIds") if isinstance(body, dict) else None)
    due_date = parse_due_date(body.get("dueDate") if isinstance(body, dict) else None)
    review_type = parse_review_type(body.get("reviewType") if isinstance(body, dict) else None)

    return {
        "facultyId": faculty_id,
        "reviewId": review_id,
        "leadId": lead_id,
        "memberIds": member_ids,
        "dueDate": due_date,
        "reviewType": review_type,
    }


def actor_ids(actor):
    if actor.get("isStaff"):
        return {"facultyId": None, "staffId": actor.get("id")}

    return {"facultyId": actor.get("id"), "staffId": None}


async def require_team_editor(faculty_id, staff_id, role_name):
    if role_name == "admin":
        staff = await find_staff_by_id(staff_id)

        if staff is None or "admin" not in staff.get("roleNames", []):
            raise HttpError(403, "Only an academic affairs admin can manage Faculty Evaluation Teams")

        return {**staff, "isGlobal": True, "isStaff": True}

    return await require_dean(faculty_id, role_name)


async def require_dean(faculty_id, role_name):
    if role_name != "division_dean":
        raise HttpError(403, "Only a division dean can manage Faculty Evaluation Teams")

    if not faculty_id:
        raise HttpError(403, "A division dean is required")

    actor = await find_faculty_by_id(faculty_id)

    if actor is None or actor.get("officeName") != "division_dean":
        raise HttpError(403, "Only a division dean can manage Faculty Evaluation Teams")

    return {**actor, "roleName": "division_dean"}


async def require_candidate(faculty_id, actor):
    candidate = await find_faculty_by_id(faculty_id)

    if candidate is None:
        raise HttpError(404, "Faculty member not found")

    if not actor.get("isGlobal") and candidate.get("division") != actor.get("division"):
        raise HttpError(403, "That faculty member is outside your division")

    if is_adjunct(candidate.get("employeeClass")):
        raise HttpError(400, "Adjunct faculty cannot be reviewed by a FET")

    return candidate


async def require_members(member_ids, lead_id):
    members = await find_faculty_records_by_ids(member_ids)
    found_ids = {member.get("id") for member in members}
    missing = [member_id for member_id in member_ids if member_id not in found_ids]

    if len(missing) > 0:
        raise HttpError(400, "One or more selected team members were not found")

    lead = next((member for member in members if member.get("id") == lead_id), None)

    return {"lead": lead, "members": members}
