from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.dossiers.aa_review import is_aa_locked
from app.lib.dossiers.action_plan import ACTION_PLAN_LABEL, can_add_action_plan
from app.lib.request_ids import require_id
from app.repositories.dossiers.dossier_lookup import (
    ensure_current_dossier,
    find_faculty_by_id,
)


def can_edit_dossier(role_name, viewer_faculty_id, dossier_faculty_id):
    if role_name == "admin":
        return True

    if viewer_faculty_id is None or dossier_faculty_id is None:
        return False

    if viewer_faculty_id == "" or dossier_faculty_id == "":
        return False

    return str(viewer_faculty_id) == str(dossier_faculty_id)


async def require_dossier_editor(req, faculty_id):
    if not faculty_id:
        raise HttpError(400, "Invalid faculty id")

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    acting = acting_from_request(req)

    if not can_edit_dossier(acting["role_name"], acting["faculty_id"], faculty_id):
        raise HttpError(403, "Only that faculty member or an admin can edit this dossier")


def dossier_edit_flags(req, faculty_id, aa_status):
    """What the viewer may do to this dossier, using the same rules the edit endpoints enforce."""
    acting = acting_from_request(req)
    can_edit = can_edit_dossier(acting["role_name"], acting["faculty_id"], faculty_id)

    return {
        "canEdit": can_edit,
        "canAdd": can_edit and (acting["is_admin"] or not is_aa_locked(aa_status)),
    }


AA_LOCKED_ERROR = "This dossier is with Academic Affairs and can no longer be edited"


def review_for_dossier(reviews, dossier_id):
    for review in reviews or []:
        if review.get("dossier_id") == dossier_id:
            return review

    return None


def is_admin_request(req):
    return req is not None and acting_from_request(req)["is_admin"]


# A past due date never locks the dossier; only Academic Affairs holding or approving it does.
async def require_unlocked_dossier(faculty_id, req=None):
    if is_admin_request(req):
        return

    dossier = await ensure_current_dossier(faculty_id)

    if dossier and is_aa_locked(dossier.get("aaStatus")):
        raise HttpError(409, AA_LOCKED_ERROR)


# The chair or dean may add an Action Plan for their own faculty even after the dossier is locked.
# Returns True for that office upload, which the read-only section rule does not apply to.
async def require_upload_access(req, faculty_id, category_label):
    acting = acting_from_request(req)

    if await can_add_action_plan(acting, faculty_id, category_label):
        return True

    if not can_edit_dossier(acting["role_name"], acting["faculty_id"], faculty_id):
        raise HttpError(403, "Only that faculty member or an admin can edit this dossier")

    await require_unlocked_dossier(faculty_id, req)

    return False


# The section is chosen in the form, which is not read yet, so this allows anyone who may
# upload to at least one section. The handler then checks the section they picked.
async def require_dossier_upload(req):
    """Checks a dossier upload is allowed; runs before the files are read."""
    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    await require_upload_access(req, faculty_id, ACTION_PLAN_LABEL)
