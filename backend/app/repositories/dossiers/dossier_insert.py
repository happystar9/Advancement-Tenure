from app.db import with_transaction
from app.repositories.dossiers.dossier_lookup import ensure_dossier_id


async def insert_dossier_doc(
    faculty_id,
    category_id,
    folder_id,
    name,
    doc_type_id,
    file_path,
    file_modified_at=None,
    is_from_academic_affairs=False,
):
    async def insert_in_transaction(client):
        dossier_id = await ensure_dossier_id(client, faculty_id)

        doc_result = await client.query(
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
          is_from_academic_affairs
       )
       VALUES ($1, $2, $3, $4, $5, FALSE, $3, $3, $6, $7, $8)
       RETURNING id, name, is_submitted, created_at""",
            [
                doc_type_id,
                category_id,
                faculty_id,
                name,
                file_path,
                folder_id if folder_id is not None else None,
                file_modified_at,
                is_from_academic_affairs,
            ],
        )

        doc = doc_result.rows[0]

        await client.query(
            """INSERT INTO dossier_doc (dossier_id, doc_id)
       VALUES ($1, $2)""",
            [dossier_id, doc["id"]],
        )

        return {
            "dossierId": dossier_id,
            "doc": doc,
        }

    return await with_transaction(insert_in_transaction)
