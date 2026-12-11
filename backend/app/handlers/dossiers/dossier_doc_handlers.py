from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, owned_phrase
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.auth.acting import acting_from_request
from app.lib.docs.file_store import save_file
from app.lib.docs.storage_location import folder_for_dossier
from app.lib.dossiers.dossier_categories import readonly_upload_error
from app.lib.dossiers.dossier_folder_name import parse_folder_upload_list
from app.lib.dossiers.dossier_permissions import (
    require_dossier_editor,
    require_unlocked_dossier,
    require_upload_access,
)
from app.lib.dossiers.dossier_uploads import (
    added_summary,
    doc_type_from_file_name,
    dossier_upload_summary,
    file_modified_values,
    parse_optional_positive_int,
    remove_stored_files,
    store_dossier_docs,
    upload_files,
)
from app.lib.docs.upload_files import upload_name_from_file_name
from app.lib.request_ids import parse_positive_int
from app.repositories.dossiers.dossier_contents import find_folder_for_faculty
from app.repositories.dossiers.dossier_delete import delete_faculty_doc
from app.repositories.dossiers.dossier_folder_repository import (
    insert_dossier_folder_upload,
)
from app.repositories.dossiers.dossier_lookup import (
    find_category_by_id,
    find_doc_type_id,
    find_faculty_by_id,
)


async def handle_post_dossier_doc(req):
    body = req.body if isinstance(req.body, dict) else None
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    files = upload_files(req)
    category_id = parse_positive_int(body.get("categoryId") if body else None)

    if not faculty_id:
        raise HttpError(400, "Invalid faculty id")

    if not files:
        raise HttpError(400, "File is required")

    if not category_id:
        raise HttpError(400, "Category is required")

    folder_id = parse_optional_positive_int(body.get("folderId") if body else None, "Invalid folder")

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    category = await find_category_by_id(category_id)

    if not category:
        raise HttpError(400, "Invalid category")

    is_office_action_plan = await require_upload_access(req, faculty_id, category.get("label"))

    blocked = "" if is_office_action_plan else readonly_upload_error(category.get("label"))

    if blocked:
        raise HttpError(400, blocked)

    if folder_id:
        folder = await find_folder_for_faculty(folder_id, faculty_id)

        if not folder or folder.get("category_id") != category_id:
            raise HttpError(400, "Invalid folder")

    stored = await store_dossier_docs(
        faculty_id,
        category_id,
        folder_id,
        files,
        file_modified_values(body.get("fileModifiedAt") if body else None, len(files)),
        await folder_for_dossier(faculty, folder_id),
    )

    names = [doc["name"] for doc in stored["docs"]]

    def summarize(actor):
        return added_summary(
            actor,
            names,
            faculty_id,
            to_person_name(faculty),
        )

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
        "json": {
            "dossierId": stored["dossierId"],
            "doc": stored["docs"][0],
            "docs": stored["docs"],
        },
    }


async def handle_delete_dossier_doc(req):
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    doc_id = parse_positive_int(req.params.get("docId"))
    await require_dossier_editor(req, faculty_id)

    await require_unlocked_dossier(faculty_id, req)

    if not doc_id:
        raise HttpError(400, "Invalid document id")

    is_admin = acting_from_request(req)["role_name"] == "admin"
    removed = await delete_faculty_doc(faculty_id, doc_id, can_remove_academic_affairs=is_admin)

    if removed is None:
        raise HttpError(404, "Document not found")

    await remove_stored_files(removed["filePaths"])

    faculty = await find_faculty_by_id(faculty_id)
    doc_name = removed["name"]

    def summarize(actor):
        return action_summary(
            actor,
            f"removed {doc_name} from",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier"),
        )

    await record_audit(
        req,
        {
            "action": "remove",
            "tableName": "doc",
            "rowId": doc_id,
            "summary": summarize,
            "details": {"names": [doc_name]},
        },
    )

    return {"status": 204}


async def handle_post_dossier_folder_upload(req):
    body = req.body if isinstance(req.body, dict) else None
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    category_id = parse_positive_int(body.get("categoryId") if body else None)

    if not faculty_id:
        raise HttpError(400, "Invalid faculty id")

    if not category_id:
        raise HttpError(400, "Category is required")

    parent_folder = parse_optional_positive_int(
        body.get("parentFolderId") if body else None,
        "Invalid parent folder",
    )
    parsed_items = parse_folder_upload_list(
        req.files,
        body.get("relativePath") if body else None,
    )
    times = file_modified_values(
        body.get("fileModifiedAt") if body else None,
        len(parsed_items),
    )

    for index, item in enumerate(parsed_items):
        item["fileModifiedAt"] = times[index]

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    category = await find_category_by_id(category_id)

    if not category:
        raise HttpError(400, "Invalid category")

    is_office_action_plan = await require_upload_access(req, faculty_id, category.get("label"))

    blocked = "" if is_office_action_plan else readonly_upload_error(category.get("label"))

    if blocked:
        raise HttpError(400, blocked)

    if parent_folder:
        folder = await find_folder_for_faculty(parent_folder, faculty_id)

        if not folder or folder.get("category_id") != category_id:
            raise HttpError(400, "Invalid parent folder")

    allowed_uploads = []
    skipped = 0

    for item in parsed_items:
        name = upload_name_from_file_name(item.get("fileName"))
        doc_type = doc_type_from_file_name(item.get("fileName"))
        doc_type_id = await find_doc_type_id(doc_type) if name else None
        file = item.get("file")

        if not name or not doc_type_id or not file or not getattr(file, "buffer", None):
            skipped += 1
            continue

        allowed_uploads.append(
            {
                "file": file,
                "folderNames": item.get("folderNames"),
                "name": name,
                "docTypeId": doc_type_id,
                "fileModifiedAt": item.get("fileModifiedAt"),
            }
        )

    if len(allowed_uploads) == 0:
        raise HttpError(400, "No allowed files in this folder")

    prepared = []

    for upload in allowed_uploads:
        file_path = await save_file(
            upload["file"].buffer,
            upload["name"],
            await folder_for_dossier(
                faculty,
                parent_folder,
                upload["folderNames"],
            ),
        )
        prepared.append(
            {
                "folderNames": upload["folderNames"],
                "name": upload["name"],
                "docTypeId": upload["docTypeId"],
                "filePath": file_path,
                "fileModifiedAt": upload.get("fileModifiedAt"),
            }
        )

    inserted = await insert_dossier_folder_upload(
        faculty_id=faculty_id,
        category_id=category_id,
        parent_folder_id=parent_folder,
        uploads=prepared,
    )

    names = [doc["name"] for doc in inserted["docs"]]

    def summarize(actor):
        return dossier_upload_summary(
            actor,
            names,
            faculty_id,
            to_person_name(faculty),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "doc",
            "rowId": inserted["docs"][0]["id"] if inserted["docs"] else None,
            "summary": summarize,
            "details": {"names": names},
        },
    )

    return {
        "status": 201,
        "json": {
            "dossierId": inserted["dossierId"],
            "uploaded": len(inserted["docs"]),
            "skipped": skipped,
        },
    }
