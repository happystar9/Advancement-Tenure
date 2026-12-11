from app.db import query, with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_delete import docs_are_linked, released_paths, remove_docs
from app.repositories.dossiers.dossier_lookup import ensure_current_dossier
from app.repositories.dossiers.past_dossier_repository import find_past_dossier


FOLDER_SQL = """
SELECT
    dossier_folder.id,
    dossier_folder.category_id,
    dossier_folder.parent_id,
    dossier_folder.name,
    dossier_category.label
FROM dossier_folder
JOIN dossier_category ON dossier_category.id = dossier_folder.category_id
WHERE dossier_folder.dossier_id = $1
ORDER BY dossier_folder.id
"""

DOC_SQL = """
SELECT
    doc.id,
    doc.name,
    doc.file_path,
    doc.doctype_id,
    doc.category_id,
    doc.folder_id,
    doc.is_sample,
    doc.is_locked,
    doc.created_at,
    doc.file_modified_at,
    dossier_category.label
FROM dossier_doc
JOIN doc ON doc.id = dossier_doc.doc_id
JOIN dossier_category ON dossier_category.id = doc.category_id
WHERE dossier_doc.dossier_id = $1
ORDER BY doc.id
"""

SOURCE_TYPE_SQL = """
SELECT review_type.type AS review_type, d.submitted_at
FROM dossier d
LEFT JOIN review rv ON rv.dossier_id = d.id
LEFT JOIN review_type ON review_type.id = rv.type_id
WHERE d.faculty_id = $1
  AND d.id = $2
ORDER BY rv.date_started DESC NULLS LAST, rv.id DESC
LIMIT 1
"""

LETTER_IN_USE = "The current Letter of Application is part of a review and cannot be replaced."


def copy_folder(row):
    return {
        "id": row["id"],
        "categoryId": row["category_id"],
        "parentId": row["parent_id"],
        "name": row["name"],
        "label": row["label"],
    }


def copy_doc(row):
    created_at = row["created_at"]

    if hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat()

    return {
        "id": row["id"],
        "categoryId": row["category_id"],
        "folderId": row["folder_id"],
        "name": row["name"],
        "label": row["label"],
        "filePath": row["file_path"],
        "docTypeId": row["doctype_id"],
        "isSample": bool(row["is_sample"]),
        "isLocked": bool(row["is_locked"]),
        "createdAt": created_at,
        "fileModifiedAt": _copy_time(row.get("file_modified_at")),
    }


def _copy_time(value):
    if value is None:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return value


async def copy_folders(dossier_id):
    result = await query(FOLDER_SQL, [dossier_id])

    return [copy_folder(row) for row in result.rows]


async def copy_docs(dossier_id):
    result = await query(DOC_SQL, [dossier_id])

    return [copy_doc(row) for row in result.rows]


async def find_copy_source(faculty_id, dossier_id):
    past = await find_past_dossier(faculty_id, dossier_id)

    if past:
        return past

    result = await query(SOURCE_TYPE_SQL, [faculty_id, dossier_id])
    row = result.rows[0] if result.rows else None

    if row and row.get("review_type") == "annual" and row.get("submitted_at"):
        raise HttpError(400, "Past annual reviews cannot be copied")

    raise HttpError(404, "Past dossier not found")


async def load_copy_context(faculty_id, source_dossier_id):
    current = await ensure_current_dossier(faculty_id)
    current_id = current["id"]

    return {
        "currentDossierId": current_id,
        "sourceFolders": await copy_folders(source_dossier_id),
        "sourceDocs": await copy_docs(source_dossier_id),
        "destFolders": await copy_folders(current_id),
        "destDocs": await copy_docs(current_id),
    }


async def apply_copy_plan(faculty_id, dossier_id, plan):
    async def copy_in_transaction(client):
        replace_ids = plan.get("replaceDocIds") or []

        if replace_ids and await docs_are_linked(client, replace_ids):
            raise HttpError(409, LETTER_IN_USE)

        removed_paths = await file_paths(client, replace_ids)

        if replace_ids:
            await remove_docs(client, replace_ids)

        folder_ids = {}

        for folder in plan["folders"]:
            parent_id = mapped_parent(folder_ids, folder.get("parentSourceId"))
            inserted = await client.query(
                """INSERT INTO dossier_folder (dossier_id, category_id, parent_id, name)
                   VALUES ($1, $2, $3, $4)
                   RETURNING id""",
                [dossier_id, folder["categoryId"], parent_id, folder["name"]],
            )
            folder_ids[folder["sourceId"]] = inserted.rows[0]["id"]

        for item in plan["docs"]:
            parent_id = mapped_parent(folder_ids, item.get("parentSourceId"))
            inserted = await client.query(
                """INSERT INTO doc (
                       doctype_id,
                       category_id,
                       faculty_id,
                       name,
                       file_path,
                       is_submitted,
                       created_by_faculty_id,
                       updated_by_faculty_id,
                       folder_id,
                       file_modified_at,
                       created_at
                   )
                   VALUES ($1, $2, $3, $4, $5, FALSE, $3, $3, $6, $7, COALESCE($8::timestamptz, NOW()))
                   RETURNING id""",
                [
                    item["docTypeId"],
                    item["categoryId"],
                    faculty_id,
                    item["name"],
                    item["filePath"],
                    parent_id,
                    item.get("fileModifiedAt"),
                    item.get("createdAt"),
                ],
            )
            await client.query(
                "INSERT INTO dossier_doc (dossier_id, doc_id) VALUES ($1, $2)",
                [dossier_id, inserted.rows[0]["id"]],
            )

        return {
            "folderCount": len(plan["folders"]),
            "docCount": len(plan["docs"]),
            "filePaths": await released_paths(client, removed_paths),
        }

    return await with_transaction(copy_in_transaction)


def mapped_parent(folder_ids, source_parent_id):
    if not source_parent_id:
        return None

    return folder_ids.get(source_parent_id)


async def file_paths(client, doc_ids):
    if not doc_ids:
        return []

    result = await client.query(
        "SELECT file_path FROM doc WHERE id = ANY($1::int[])",
        [doc_ids],
    )

    return [row["file_path"] for row in result.rows]
