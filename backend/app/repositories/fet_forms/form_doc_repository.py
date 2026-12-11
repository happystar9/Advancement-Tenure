from app.db import query, with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_lookup import ensure_dossier_id, find_doc_type_id
from app.repositories.fet_forms.review_form_repository import (
    find_category_id_by_label,
)


async def insert_form_file_doc(
    candidate_faculty_id,
    actor_id,
    category_label,
    name,
    doc_type,
    file_path,
):
    category_id = await find_category_id_by_label(category_label)

    if not category_id and category_label == "Annual Evaluations":
        category_id = await find_category_id_by_label("Annual Reviews")
    doc_type_id = await find_doc_type_id(doc_type)

    if not category_id:
        raise HttpError(500, "Document category is missing")

    if not doc_type_id:
        raise HttpError(400, "File type is not allowed")

    async def insert_doc(client):
        dossier_id = await ensure_dossier_id(client, candidate_faculty_id)
        inserted = await client.query(
            """INSERT INTO doc (
          doctype_id,
          category_id,
          faculty_id,
          name,
          file_path,
          is_submitted,
          created_by_faculty_id,
          updated_by_faculty_id
       )
       VALUES ($1, $2, $3, $4, $5, FALSE, $6, $6)
       RETURNING id""",
            [doc_type_id, category_id, candidate_faculty_id, name, file_path, actor_id],
        )

        doc_id = inserted.rows[0]["id"]

        await client.query(
            """INSERT INTO dossier_doc (dossier_id, doc_id)
       VALUES ($1, $2)""",
            [dossier_id, doc_id],
        )

        return doc_id

    return await with_transaction(insert_doc)


async def mark_doc_submitted(client, doc_id):
    if not doc_id:
        return

    await client.query(
        """UPDATE doc
     SET is_submitted = TRUE,
         updated_at = NOW()
     WHERE id = $1""",
        [doc_id],
    )


async def move_doc_path(old_path, new_path):
    await query(
        """UPDATE doc
     SET file_path = $2
     WHERE file_path = $1""",
        [old_path, new_path],
    )
