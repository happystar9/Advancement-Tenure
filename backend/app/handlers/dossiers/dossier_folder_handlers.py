from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, owned_phrase
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.auth.acting import acting_from_request
from app.lib.dossiers.dossier_folder_name import (
    is_valid_folder_name,
    normalize_folder_name,
)
from app.lib.dossiers.dossier_permissions import (
    require_dossier_editor,
    require_unlocked_dossier,
    require_upload_access,
)
from app.lib.dossiers.dossier_uploads import (
    parse_optional_positive_int,
    remove_stored_files,
)
from app.lib.request_ids import parse_positive_int
from app.repositories.dossiers.dossier_delete import delete_faculty_folder
from app.repositories.dossiers.dossier_folder_repository import insert_dossier_folder
from app.repositories.dossiers.dossier_lookup import (
    find_category_by_id,
    find_faculty_by_id,
)


async def handle_post_dossier_folder(req):
    body = req.body if isinstance(req.body, dict) else None
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    category_id = parse_positive_int(body.get("categoryId") if body else None)
    name = normalize_folder_name(body.get("name") if body else None)

    if not faculty_id:
        raise HttpError(400, "Invalid faculty id")

    if not category_id:
        raise HttpError(400, "Category is required")

    parent_folder = parse_optional_positive_int(
        body.get("parentFolderId") if body else None,
        "Invalid parent folder",
    )

    if not is_valid_folder_name(name):
        raise HttpError(400, "Invalid folder name")

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    category = await find_category_by_id(category_id)

    if not category:
        raise HttpError(400, "Invalid category")

    await require_upload_access(req, faculty_id, category.get("label"))

    if category.get("label") == "MOUs/LOAs":
        raise HttpError(400, "MOUs/LOAs folders cannot be created")

    inserted = await insert_dossier_folder(
        faculty_id=faculty_id,
        category_id=category_id,
        parent_folder_id=parent_folder,
        name=name,
    )

    folder_name = inserted["folder"]["name"]

    def summarize(actor):
        return action_summary(
            actor,
            f"created folder {folder_name} in",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "dossier_folder",
            "rowId": inserted["folder"]["id"],
            "summary": summarize,
        },
    )

    return {
        "status": 201,
        "json": {
            "dossierId": inserted["dossierId"],
            "folder": inserted["folder"],
        },
    }


async def handle_delete_dossier_folder(req):
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    folder_id = parse_positive_int(req.params.get("folderId"))
    await require_dossier_editor(req, faculty_id)

    await require_unlocked_dossier(faculty_id, req)

    if not folder_id:
        raise HttpError(400, "Invalid folder id")

    is_admin = acting_from_request(req)["role_name"] == "admin"
    removed = await delete_faculty_folder(faculty_id, folder_id, can_remove_academic_affairs=is_admin)

    if removed is None:
        raise HttpError(404, "Folder not found")

    await remove_stored_files(removed["filePaths"])

    faculty = await find_faculty_by_id(faculty_id)
    folder_name = removed["name"]

    def summarize(actor):
        return action_summary(
            actor,
            f"removed folder {folder_name} from",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "remove",
            "tableName": "dossier_folder",
            "rowId": folder_id,
            "summary": summarize,
            "details": {"names": [folder_name]},
        },
    )

    return {"status": 204}
