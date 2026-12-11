import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, possessive
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.auth.acting import acting_from_request
from app.lib.docs.packet_dossier import (
    copy_finished_dossier_quietly,
    remove_dossier_copies_quietly,
)
from app.lib.docs.review_access import sync_review_access
from app.lib.docs.storage_location import folder_for_dossier
from app.lib.dossiers.aa_review import (
    DECISION_FROM,
    DECISION_TO,
    aa_decision_error,
    needs_aa_review,
    parse_extension,
    parse_return_note,
    require_aa_admin,
    returned_due_date,
)
from app.lib.dossiers.dossier_categories import ACADEMIC_AFFAIRS_SECTIONS
from app.lib.dossiers.dossier_permissions import review_for_dossier
from app.lib.dossiers.dossier_uploads import (
    added_summary,
    file_modified_values,
    store_dossier_docs,
    upload_files,
)
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.request_ids import require_id, parse_positive_int
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.dossiers.dossier_aa_repository import (
    find_current_aa_dossier,
    record_aa_decision,
    set_due_extension,
)
from app.repositories.dossiers.dossier_lookup import find_faculty_by_id
from app.repositories.dossiers.dossier_walk_repository import find_faculty_reviews
from app.repositories.fet_forms.review_form_repository import find_category_id_by_label
from app.lib.email.review_notifications import notify_dossier_decision

logger = logging.getLogger("app")

DECISION_VERBS = {
    "approve": ("approved", "and sent it to the FET"),
    "return": ("returned", "to the faculty member"),
    "undo": ("pulled back", "from the FET"),
}


async def current_dossier_due(faculty_id, dossier_id):
    current = review_for_dossier(await find_faculty_reviews(faculty_id), dossier_id)

    if not current:
        return None

    return review_deadlines(current, await load_academic_semesters())["dossierDue"]


async def return_fields(decision, body, faculty_id, dossier_id):
    if decision != "return":
        return {"note": None, "extension": None}, None

    note, note_error = parse_return_note(body.get("note"))

    if note_error:
        return None, note_error

    extension, extension_error = parse_extension(body.get("dueExtendedTo"))

    if extension_error:
        return None, extension_error

    current_due = await current_dossier_due(faculty_id, dossier_id)

    return {"note": note, "extension": returned_due_date(current_due, extension)}, None


async def share_with_fet(review_id):
    if not review_id:
        return

    # A failed SharePoint sync must not stop the dossier decision; it is retried later.
    try:
        await sync_review_access(review_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s dossier access will be retried.", review_id)


def needs_review_decision(dossier):
    """A dossier submitted before its FET exists has no review yet, so its own status decides."""
    if dossier.get("review_id"):
        return needs_aa_review(dossier.get("review_type"))

    return bool(dossier.get("aa_status"))


async def handle_post_dossier_aa_decision(req):
    require_aa_admin(req)

    faculty_id = parse_positive_int(req.params.get("facultyId"))
    decision = req.params.get("decision")

    if not faculty_id or decision not in DECISION_FROM:
        raise HttpError(400, "Invalid dossier decision")

    dossier = await find_current_aa_dossier(faculty_id)

    if not dossier or not needs_review_decision(dossier):
        raise HttpError(404, "No dossier needs Academic Affairs review")

    error = aa_decision_error(dossier.get("aa_status"), decision)

    if error:
        raise HttpError(409, error)

    body = req.body if isinstance(req.body, dict) else {}
    fields, field_error = await return_fields(decision, body, faculty_id, dossier["id"])

    if fields is None:
        raise HttpError(400, field_error)

    is_saved = await record_aa_decision(
        dossier["id"],
        DECISION_FROM[decision],
        DECISION_TO[decision],
        acting_from_request(req)["staff_id"],
        note=fields["note"],
        extension=fields["extension"],
    )

    if not is_saved:
        raise HttpError(409, "This dossier's status changed. Reload the page and try again")

    if decision in ("approve", "undo"):
        await share_with_fet(dossier.get("review_id"))

    if decision == "approve":
        await copy_finished_dossier_quietly(dossier["id"])

    if decision == "undo":
        await remove_dossier_copies_quietly(dossier["id"])

    faculty = await find_faculty_by_id(faculty_id)
    verb, tail = DECISION_VERBS[decision]

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "dossier",
            "rowId": dossier["id"],
            "summary": lambda actor: action_summary(
                actor, verb, f"{possessive(to_person_name(faculty))} dossier {tail}",
            ),
            "details": {
                "decision": decision,
                "note": fields["note"],
                "dueExtendedTo": fields["extension"].isoformat() if fields["extension"] else None,
            },
        },
    )

    await notify_dossier_decision(dossier.get("review_id"), decision, fields["note"], dossier.get("submitted_at"))

    return {"status": 200, "json": {"dossierId": dossier["id"], "aaStatus": DECISION_TO[decision]}}


async def find_section_category_id(labels):
    for label in labels:
        category_id = await find_category_id_by_label(label)

        if category_id:
            return category_id

    return None


async def require_aa_upload(req, section_key):
    """Checks an Academic Affairs upload is allowed; runs before the files are read."""
    if acting_from_request(req)["role_name"] != "admin":
        raise HttpError(403, f"Only an admin can upload {ACADEMIC_AFFAIRS_SECTIONS[section_key]['noun']}")


async def handle_post_dossier_aa_upload(req, section_key):
    section = ACADEMIC_AFFAIRS_SECTIONS[section_key]
    body = req.body if isinstance(req.body, dict) else None
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    files = upload_files(req)

    await require_aa_upload(req, section_key)

    if not faculty_id:
        raise HttpError(400, "Invalid faculty id")

    if not files:
        raise HttpError(400, "File is required")

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    category_id = await find_section_category_id(section["labels"])

    if not category_id:
        raise HttpError(500, f"{section['labels'][0]} category is missing")

    stored = await store_dossier_docs(
        faculty_id,
        category_id,
        None,
        files,
        file_modified_values(body.get("fileModifiedAt") if body else None, len(files)),
        await folder_for_dossier(faculty, None),
        is_from_academic_affairs=True,
    )

    names = [doc["name"] for doc in stored["docs"]]

    def summarize(actor):
        return added_summary(actor, names, faculty_id, to_person_name(faculty))

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "doc",
            "rowId": stored["docs"][0]["id"],
            "summary": summarize,
            "details": {"names": names},
        },
    )

    return {
        "status": 201,
        "json": {"dossierId": stored["dossierId"], "docs": stored["docs"]},
    }


def extension_summary(actor, faculty, extension):
    target = f"{possessive(to_person_name(faculty))} dossier due date"

    if extension:
        return action_summary(actor, "extended", f"{target} to {extension.isoformat()}")

    return action_summary(actor, "removed the extension on", target)


async def handle_patch_dossier_due_extension(req):
    require_aa_admin(req)

    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    body = req.body if isinstance(req.body, dict) else {}
    extension, error = parse_extension(body.get("dueExtendedTo"))

    if error:
        raise HttpError(400, error)

    dossier = await find_current_aa_dossier(faculty_id)

    if not dossier or not await set_due_extension(dossier["id"], extension):
        raise HttpError(404, "Dossier not found")

    faculty = await find_faculty_by_id(faculty_id)

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "dossier",
            "rowId": dossier["id"],
            "summary": lambda actor: extension_summary(actor, faculty, extension),
            "details": {"dueExtendedTo": extension.isoformat() if extension else None},
        },
    )

    return {
        "status": 200,
        "json": {"dossierId": dossier["id"], "dueExtendedTo": extension.isoformat() if extension else None},
    }
