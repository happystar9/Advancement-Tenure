from app.db import with_transaction
from app.errors import HttpError
from app.lib.dossiers.dossier_categories import ACADEMIC_AFFAIRS_DELETE_ERROR

IN_USE_SQL = """
SELECT 1
FROM course_observation
WHERE doc_id = ANY($1::int[])
UNION ALL
SELECT 1
FROM comprehensive_review
WHERE doc_id = ANY($1::int[])
UNION ALL
SELECT 1
FROM doc_review
WHERE doc_id = ANY($1::int[])
LIMIT 1
"""

TREE_SQL = """
WITH RECURSIVE tree AS (
    SELECT id
    FROM dossier_folder
    WHERE id = $1
      AND dossier_id = $2
    UNION ALL
    SELECT child.id
    FROM dossier_folder child
    JOIN tree ON child.parent_id = tree.id
)
SELECT id FROM tree
"""


async def docs_are_linked(client, doc_ids):
    if not doc_ids:
        return False

    result = await client.query(IN_USE_SQL, [doc_ids])

    return bool(result.rows)


async def remove_docs(client, doc_ids):
    if not doc_ids:
        return

    await client.query(
        "DELETE FROM dossier_doc WHERE doc_id = ANY($1::int[])",
        [doc_ids],
    )
    await client.query(
        "DELETE FROM doc WHERE id = ANY($1::int[])",
        [doc_ids],
    )


async def released_paths(client, file_paths):
    paths = [path for path in file_paths if path]

    if not paths:
        return []

    result = await client.query(
        "SELECT file_path FROM doc WHERE file_path = ANY($1::text[])",
        [paths],
    )
    still_used = {row["file_path"] for row in result.rows}

    return [path for path in paths if path not in still_used]


async def remove_replaced_doc(client, old_doc_id, new_doc_id=None):
    """Deletes a draft's previous doc once the draft no longer points at it; returns its stored paths nothing else uses."""
    if not old_doc_id or old_doc_id == new_doc_id:
        return []

    found = await client.query("SELECT file_path FROM doc WHERE id = $1", [old_doc_id])

    if not found.rows:
        return []

    await remove_docs(client, [old_doc_id])

    return await released_paths(client, [found.rows[0]["file_path"]])


async def delete_folder_rows(client, folder_ids):
    remaining = list(folder_ids)

    while remaining:
        deleted = await client.query(
            """DELETE FROM dossier_folder
         WHERE id = ANY($1::int[])
           AND NOT EXISTS (
             SELECT 1
             FROM dossier_folder child
             WHERE child.parent_id = dossier_folder.id
           )
         RETURNING id""",
            [remaining],
        )

        if not deleted.rows:
            raise RuntimeError("Could not delete folder")

        removed = {row["id"] for row in deleted.rows}
        remaining = [folder_id for folder_id in remaining if folder_id not in removed]


async def delete_faculty_doc(faculty_id, doc_id, can_remove_academic_affairs=False):
    async def remove_doc(client):
        found = await client.query(
            """SELECT doc.id, doc.name, doc.file_path, doc.is_locked, doc.is_from_academic_affairs
         FROM doc
         JOIN dossier_doc ON dossier_doc.doc_id = doc.id
         JOIN dossier ON dossier.id = dossier_doc.dossier_id
         WHERE doc.id = $1
           AND dossier.faculty_id = $2""",
            [doc_id, faculty_id],
        )

        if not found.rows:
            return None

        row = found.rows[0]

        if row["is_locked"]:
            raise HttpError(409, "The Action Plan cannot be changed.")

        if row["is_from_academic_affairs"] and not can_remove_academic_affairs:
            raise HttpError(409, ACADEMIC_AFFAIRS_DELETE_ERROR)

        if await docs_are_linked(client, [row["id"]]):
            raise HttpError(409, "This file is part of a review and cannot be deleted.")

        await remove_docs(client, [row["id"]])

        return {
            "name": row["name"],
            "filePaths": await released_paths(client, [row["file_path"]]),
        }

    return await with_transaction(remove_doc)


async def delete_faculty_folder(faculty_id, folder_id, can_remove_academic_affairs=False):
    async def remove_folder(client):
        found = await client.query(
            """SELECT dossier_folder.id, dossier_folder.dossier_id, dossier_folder.name
         FROM dossier_folder
         JOIN dossier ON dossier.id = dossier_folder.dossier_id
         WHERE dossier_folder.id = $1
           AND dossier.faculty_id = $2""",
            [folder_id, faculty_id],
        )

        if not found.rows:
            return None

        row = found.rows[0]
        tree = await client.query(TREE_SQL, [row["id"], row["dossier_id"]])
        folder_ids = [item["id"] for item in tree.rows]
        docs = await client.query(
            """SELECT id, file_path, is_locked, is_from_academic_affairs
         FROM doc
         WHERE folder_id = ANY($1::int[])""",
            [folder_ids],
        )
        doc_ids = [item["id"] for item in docs.rows]

        if any(item["is_from_academic_affairs"] for item in docs.rows) and not can_remove_academic_affairs:
            raise HttpError(409, ACADEMIC_AFFAIRS_DELETE_ERROR)

        if any(item["is_locked"] for item in docs.rows):
            raise HttpError(409, "The Action Plan cannot be changed.")

        if await docs_are_linked(client, doc_ids):
            raise HttpError(409, "A file in this folder is part of a review and cannot be deleted.")

        await remove_docs(client, doc_ids)
        await delete_folder_rows(client, folder_ids)

        return {
            "name": row["name"],
            "filePaths": await released_paths(
                client,
                [item["file_path"] for item in docs.rows],
            ),
        }

    return await with_transaction(remove_folder)
