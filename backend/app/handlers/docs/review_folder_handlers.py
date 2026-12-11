import asyncio
import logging

from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, possessive
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request, require_staff_actor
from app.lib.auth.roles import FET_ROLES
from app.lib.docs.graph_items import item_web_url
from app.lib.docs.packet_dossier import copy_dossier_quietly
from app.lib.docs.review_sharepoint_grant import share_review_folder
from app.lib.docs.storage_location import (
    COMPREHENSIVE,
    LETTERS,
    OBSERVATIONS,
    dossiers_folder,
    faculty_storage_folder,
    folder_for_review,
)
from app.lib.fet_forms.form_pdf import refresh_quietly
from app.lib.fet_forms.form_pdf_refresh import refresh_review_pdfs
from app.lib.request_ids import require_id, parse_positive_int
from app.lib.people.names import full_name
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.table.packet_forward_repository import find_packet_forwards
from app.repositories.review_folder_grants import (
    dossier_storage_folder,
    has_open_review_access,
)

logger = logging.getLogger("app")
DOSSIER_NO_ACCESS = "Your access to this dossier has ended or has not started yet"
DOSSIER_NOT_CREATED = "This dossier folder has not been created in SharePoint yet"


async def _can_open(acting, review_id):
    if acting["is_admin"]:
        return True

    faculty_id = acting["faculty_id"]

    if faculty_id is None or acting["role_name"] not in FET_ROLES:
        return False

    return await has_open_review_access(review_id, faculty_id)


async def handle_open_review_folder(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    if not await _can_open(acting_from_request(req), review_id):
        raise HttpError(403, DOSSIER_NO_ACCESS)

    candidate = await dossier_storage_folder(review_id)

    if not candidate:
        raise HttpError(404, DOSSIER_NOT_CREATED)

    try:
        folder = dossiers_folder(await faculty_storage_folder(candidate["faculty_id"]))
        url = await asyncio.to_thread(item_web_url, folder)
    except Exception:
        logger.exception("Could not open the dossier folder for review %s", review_id)
        raise HttpError(404, DOSSIER_NOT_CREATED)

    name = full_name(candidate.get("first_name"), candidate.get("last_name"))
    await record_audit(req, {
        "action": "view", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "opened", f"{possessive(name)} dossier folder in SharePoint"),
    })

    return {"status": 302, "url": url}


PACKET_NO_ACCESS = "Only Academic Affairs, the Provost, or the President can open this review folder"
PACKET_NOT_SENT = "This packet has not been sent to you yet"
PACKET_NOT_FINALIZED = "The FET has not finalized this packet yet"
# Academic Affairs can open the packet once the FET forwards it; the Provost and President once A&T does.
SENT_COLUMNS = {"admin": "fet_forward", "provost": "at_forward", "president": "at_forward"}
NOT_SHARED = "Could not open this review folder in SharePoint. Try again in a few minutes"


async def _is_sent_to(review_id, role_name):
    forwards = await find_packet_forwards(review_id)

    return bool(forwards and forwards.get(SENT_COLUMNS[role_name]))


async def handle_open_review_files_folder(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    role_name = acting_from_request(req)["role_name"]

    if role_name not in SENT_COLUMNS:
        raise HttpError(403, PACKET_NO_ACCESS)

    staff = await require_staff_actor(req, role_name, PACKET_NO_ACCESS)

    if not await _is_sent_to(review_id, role_name):
        raise HttpError(403, PACKET_NOT_FINALIZED if role_name == "admin" else PACKET_NOT_SENT)

    # Forms submitted before PDFs existed, or whose PDF failed to save, get one before the folder opens,
    # and a packet forwarded before the dossier was copied gets its copy.
    await refresh_quietly(refresh_review_pdfs, review_id)
    await copy_dossier_quietly(review_id)

    try:
        folder = await share_review_folder(review_id, [staff.get("email")])
        url = await asyncio.to_thread(item_web_url, folder)
    except Exception:
        logger.exception("Could not open the review folder for review %s", review_id)
        raise HttpError(502, NOT_SHARED)

    review = await find_review_form_context(review_id)
    name = str((review or {}).get("candidateName") or "").strip()
    target = f"{possessive(name)} review folder in SharePoint" if name else "a review folder in SharePoint"
    await record_audit(req, {
        "action": "view", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "opened", target),
    })

    return {"status": 302, "url": url}


SECTION_NO_ACCESS = "Only Academic Affairs can open this folder"
SECTION_NOT_CREATED = "This folder has not been created in SharePoint yet"
SECTIONS = {
    "observations": OBSERVATIONS,
    "comprehensive": COMPREHENSIVE,
    "letters": LETTERS,
}


async def handle_open_review_section_folder(req):
    review_id = parse_positive_int(req.params.get("reviewId"))
    section = SECTIONS.get(str(req.params.get("section") or ""))

    if not review_id or not section:
        raise HttpError(400, "Invalid review folder")

    if not acting_from_request(req)["is_admin"]:
        raise HttpError(403, SECTION_NO_ACCESS)

    await refresh_quietly(refresh_review_pdfs, review_id)
    await copy_dossier_quietly(review_id)

    try:
        folder = await folder_for_review(review_id, section)
        url = await asyncio.to_thread(item_web_url, folder)
    except Exception:
        logger.exception("Could not open the %s folder for review %s", section, review_id)
        raise HttpError(404, SECTION_NOT_CREATED)

    await _audit_open(req, review_id, section)

    return {"status": 302, "url": url}


async def _audit_open(req, review_id, section):
    review = await find_review_form_context(review_id)
    name = str((review or {}).get("candidateName") or "").strip()
    folder_name = section.lower()
    target = f"{possessive(name)} {folder_name} folder in SharePoint" if name else f"a {folder_name} folder in SharePoint"

    await record_audit(req, {
        "action": "view", "tableName": "review", "rowId": review_id,
        "summary": lambda actor: action_summary(actor, "opened", target),
    })
