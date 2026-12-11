from app.db import query, with_transaction
from app.lib.fet_forms.recommendation_letter import DISSENT_CATEGORY
from app.repositories.fet_forms.review_doc_repository import (
    attach_review_doc,
    remove_review_doc,
    replace_review_doc_file,
)
from app.repositories.row_values import prop


DISSENT_FROM_SQL = """
  SELECT
    f.id AS faculty_id,
    TRIM(f.first_name || ' ' || f.last_name) AS name,
    role.name AS role_name,
    COALESCE(fr.removed_at IS NOT NULL, FALSE) AS is_removed,
    doc.id AS doc_id,
    doc.updated_at,
    doc.file_path
  FROM doc_review dr
  JOIN doc ON doc.id = dr.doc_id
  JOIN dossier_category dc ON dc.id = doc.category_id
  JOIN faculty f ON f.id = doc.created_by_faculty_id
  LEFT JOIN fac_review fr
    ON fr.review_id = dr.review_id
   AND fr.fac_id = f.id
  LEFT JOIN role ON role.id = fr.role_id
  WHERE dr.review_id = $1
    AND dc.label = $2
"""

SELECT_SQL = f"""{DISSENT_FROM_SQL}  ORDER BY f.last_name, f.first_name, doc.id
"""

OWN_DISSENT_SQL = f"""{DISSENT_FROM_SQL}    AND f.id = $3
  ORDER BY doc.updated_at DESC, doc.id DESC
  LIMIT 1
"""


async def find_dissent_letters(review_id):
    result = await query(SELECT_SQL, [review_id, DISSENT_CATEGORY])

    return result.rows


async def find_own_dissent(review_id, faculty_id):
    result = await query(OWN_DISSENT_SQL, [review_id, DISSENT_CATEGORY, faculty_id])

    return result.rows[0] if result.rows else None


async def save_dissent(review_id, doc_id, actor_id, existing, name, file_path):
    async def write_dissent(client):
        if existing:
            await replace_review_doc_file(
                client,
                prop(existing, "doc_id"),
                name,
                file_path,
                actor_id,
            )
            return

        await attach_review_doc(client, review_id, doc_id, actor_id)

    await with_transaction(write_dissent)

    return await find_own_dissent(review_id, actor_id)


async def delete_own_dissent(review_id, faculty_id):
    existing = await find_own_dissent(review_id, faculty_id)

    if not existing:
        return None

    doc_id = prop(existing, "doc_id")
    unused_paths = await remove_review_doc(review_id, doc_id, prop(existing, "file_path"))

    return {"docId": doc_id, "unusedPaths": unused_paths}
