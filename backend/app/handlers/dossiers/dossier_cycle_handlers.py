from app.errors import HttpError, ValidationError
from app.handlers.dossiers.dossier_handlers import handle_get_dossier
from app.lib.audit.audit_summary import action_summary, owned_phrase
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.dossiers.copy_plan import NothingToCopy, build_copy_plan
from app.lib.dossiers.copy_preview import copy_preview
from app.lib.dossiers.copy_rules import copyable_category_ids, hyphen_year
from app.lib.dossiers.dossier_permissions import (
    require_dossier_editor,
    require_unlocked_dossier,
)
from app.lib.dossiers.dossier_uploads import remove_stored_files
from app.lib.request_ids import parse_positive_int
from app.repositories.dossiers.dossier_contents import find_dossier_categories
from app.repositories.dossiers.dossier_copy import (
    apply_copy_plan,
    find_copy_source,
    load_copy_context,
)
from app.repositories.dossiers.dossier_cycle import (
    carry_readonly_docs,
    clear_cycle_choice,
    previous_finished_dossier,
)
from app.repositories.dossiers.dossier_lookup import (
    ensure_current_dossier,
    find_faculty_by_id,
)


def parse_id_list(body, key):
    if not isinstance(body, dict):
        return None

    if body.get(key) is None:
        return []

    value = body.get(key)

    if not isinstance(value, list):
        return None

    parsed = []

    for item in value:
        number = parse_positive_int(item)

        if not number:
            return None

        if number not in parsed:
            parsed.append(number)

    return parsed


def planned_renames(plan):
    renames = []

    for item in list(plan["folders"]) + list(plan["docs"]):
        if not item.get("renamedFrom"):
            continue

        renames.append({"from": item["renamedFrom"], "to": item["name"]})

    return renames


async def _load_requested_copy(req):
    body = req.body if isinstance(req.body, dict) else None
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    await require_dossier_editor(req, faculty_id)

    source_id = parse_positive_int(body.get("sourceDossierId") if body else None)
    category_ids = parse_id_list(body, "categoryIds")
    folder_ids = parse_id_list(body, "folderIds")
    doc_ids = parse_id_list(body, "docIds")

    if not source_id:
        raise HttpError(400, "Source dossier is required")

    if category_ids is None or folder_ids is None or doc_ids is None:
        raise HttpError(400, "Invalid items to copy")

    await require_unlocked_dossier(faculty_id, req)

    source = await find_copy_source(faculty_id, source_id)
    context = await load_copy_context(faculty_id, source_id)
    categories = await find_dossier_categories()

    return {
        "facultyId": faculty_id,
        "sourceId": source_id,
        "academicYear": hyphen_year(source.get("academicYear")),
        "categoryIds": category_ids,
        "folderIds": folder_ids,
        "docIds": doc_ids,
        "context": context,
        "categoryLabels": {category["id"]: category["label"] for category in categories},
    }


def _plan_requested_copy(requested):
    context = requested["context"]

    return build_copy_plan(
        context["sourceFolders"],
        context["sourceDocs"],
        context["destFolders"],
        context["destDocs"],
        requested["categoryIds"],
        requested["folderIds"],
        requested["docIds"],
        requested["academicYear"],
        requested["categoryLabels"],
    )


async def handle_post_dossier_copy_preview(req):
    requested = await _load_requested_copy(req)

    try:
        plan = _plan_requested_copy(requested)
    except ValidationError as error:
        return {"status": 200, "json": {"error": str(error)}}

    return {"status": 200, "json": copy_preview(plan, requested["categoryLabels"])}


async def handle_post_dossier_copy(req):
    requested = await _load_requested_copy(req)
    faculty_id = requested["facultyId"]
    plan = _plan_requested_copy(requested)

    applied = await apply_copy_plan(faculty_id, requested["context"]["currentDossierId"], plan)

    await remove_stored_files(applied.get("filePaths") or [])
    await audit_copy(req, faculty_id, requested["sourceId"], applied)
    loaded = await handle_get_dossier(req)

    if isinstance(loaded.get("json"), dict):
        loaded["json"]["copied"] = {
            "folderCount": applied["folderCount"],
            "docCount": applied["docCount"],
            "renames": planned_renames(plan),
        }

    return loaded


async def audit_copy(req, faculty_id, source_id, applied):
    faculty = await find_faculty_by_id(faculty_id)
    doc_count = applied["docCount"]
    noun = "file" if doc_count == 1 else "files"

    def summarize(actor):
        return action_summary(
            actor,
            f"copied {doc_count} {noun} from a past dossier into",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "dossier_doc",
            "rowId": source_id,
            "summary": summarize,
            "details": {
                "sourceDossierId": source_id,
                "folderCount": applied["folderCount"],
                "docCount": doc_count,
            },
        },
    )


async def handle_post_dossier_cycle(req):
    body = req.body if isinstance(req.body, dict) else {}
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    await require_dossier_editor(req, faculty_id)

    choice = body.get("choice")

    if choice not in ("continue", "blank"):
        raise HttpError(400, "Choose continue or blank")

    await require_unlocked_dossier(faculty_id, req)

    current = await ensure_current_dossier(faculty_id)

    if not current or not current.get("needsCycleChoice"):
        raise HttpError(409, "This dossier cycle has already been started")

    previous = await previous_finished_dossier(faculty_id, current["id"])

    if choice == "continue":
        if not previous:
            raise HttpError(400, "No past dossier is available")

        await _copy_faculty_files(faculty_id, previous)

    if previous:
        await carry_readonly_docs(previous["id"], current["id"])

    await clear_cycle_choice(current["id"])
    await _audit_cycle(req, faculty_id, choice, previous)
    return await handle_get_dossier(req)


async def _copy_faculty_files(faculty_id, previous):
    context = await load_copy_context(faculty_id, previous["id"])
    categories = await find_dossier_categories()
    labels = {category["id"]: category["label"] for category in categories}
    category_ids = copyable_category_ids(context["sourceFolders"], context["sourceDocs"])

    if not category_ids:
        return

    try:
        plan = build_copy_plan(
            context["sourceFolders"],
            context["sourceDocs"],
            context["destFolders"],
            context["destDocs"],
            category_ids,
            [],
            [],
            hyphen_year(previous.get("academicYear")),
            labels,
        )
    except NothingToCopy:
        return

    await apply_copy_plan(faculty_id, context["currentDossierId"], plan)


async def _audit_cycle(req, faculty_id, choice, previous):
    faculty = await find_faculty_by_id(faculty_id)
    verb = "continued" if choice == "continue" else "started a blank"

    def summarize(actor):
        return action_summary(
            actor,
            f"{verb} dossier cycle for",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "dossier",
            "rowId": previous["id"] if previous else faculty_id,
            "summary": summarize,
            "details": {"choice": choice},
        },
    )
