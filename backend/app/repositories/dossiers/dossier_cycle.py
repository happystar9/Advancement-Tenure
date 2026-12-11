from app.db import query, with_transaction
from app.lib.dossiers.academic_year import academic_year_label
from app.lib.dossiers.dossier_categories import READONLY_LABELS


async def previous_finished_dossier(faculty_id, current_id):
    result = await query(
        """SELECT id, created_date
           FROM dossier
           WHERE faculty_id = $1
             AND id <> $2
             AND (submitted_at IS NOT NULL OR EXISTS (
               SELECT 1 FROM review rv WHERE rv.dossier_id = dossier.id AND rv.ended_early_at IS NOT NULL
             ))
           ORDER BY created_date DESC, id DESC
           LIMIT 1""",
        [faculty_id, current_id],
    )

    if not result.rows:
        return None

    row = result.rows[0]

    return {
        "id": row["id"],
        "academicYear": academic_year_label(row["created_date"]),
    }


async def faculty_has_past_dossier(faculty_id, current_id):
    result = await query(
        """SELECT 1
           FROM dossier d
           JOIN review rv ON rv.dossier_id = d.id
           JOIN review_type ON review_type.id = rv.type_id
           WHERE d.faculty_id = $1
             AND (d.submitted_at IS NOT NULL OR rv.ended_early_at IS NOT NULL)
             AND d.id <> $2
             AND review_type.type <> 'annual'
           LIMIT 1""",
        [faculty_id, current_id or 0],
    )

    return bool(result.rows)


async def clear_cycle_choice(dossier_id):
    await query(
        "UPDATE dossier SET needs_cycle_choice = FALSE WHERE id = $1",
        [dossier_id],
    )


async def carry_readonly_docs(source_id, dest_id):
    labels = list(READONLY_LABELS)

    async def carry(client):
        folders = await client.query(
            """SELECT dossier_folder.id, dossier_folder.category_id,
                      dossier_folder.parent_id, dossier_folder.name
               FROM dossier_folder
               JOIN dossier_category ON dossier_category.id = dossier_folder.category_id
               WHERE dossier_folder.dossier_id = $1
                 AND dossier_category.label = ANY($2::text[])
               ORDER BY dossier_folder.id""",
            [source_id, labels],
        )
        folder_ids = {}

        for folder in _folder_order(folders.rows):
            parent_id = folder_ids.get(folder["parent_id"])
            inserted = await client.query(
                """INSERT INTO dossier_folder (dossier_id, category_id, parent_id, name)
                   VALUES ($1, $2, $3, $4)
                   RETURNING id""",
                [dest_id, folder["category_id"], parent_id, folder["name"]],
            )
            folder_ids[folder["id"]] = inserted.rows[0]["id"]

        docs = await client.query(
            """SELECT doc.doctype_id, doc.category_id, doc.faculty_id, doc.name,
                      doc.file_path, doc.is_submitted, doc.is_locked, doc.created_at,
                      doc.file_modified_at, doc.created_by_faculty_id, doc.folder_id,
                      doc.is_from_academic_affairs
               FROM doc
               JOIN dossier_doc ON dossier_doc.doc_id = doc.id
               JOIN dossier_category ON dossier_category.id = doc.category_id
               WHERE dossier_doc.dossier_id = $1
                 AND dossier_category.label = ANY($2::text[])
                 AND doc.is_sample = FALSE
                 AND NOT EXISTS (
                   SELECT 1
                   FROM dossier_doc dest_link
                   JOIN doc dest_doc ON dest_doc.id = dest_link.doc_id
                   WHERE dest_link.dossier_id = $3
                     AND dest_doc.file_path = doc.file_path
                     AND dest_doc.category_id = doc.category_id
                 )""",
            [source_id, labels, dest_id],
        )

        for doc in docs.rows:
            inserted = await client.query(
                """INSERT INTO doc (
                       doctype_id, category_id, faculty_id, name, file_path,
                       is_submitted, is_locked, created_at, file_modified_at,
                       created_by_faculty_id, updated_by_faculty_id, folder_id,
                       is_from_academic_affairs
                   )
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $10, $11, $12)
                   RETURNING id""",
                [
                    doc["doctype_id"],
                    doc["category_id"],
                    doc["faculty_id"],
                    doc["name"],
                    doc["file_path"],
                    doc["is_submitted"],
                    doc["is_locked"],
                    doc["created_at"],
                    doc["file_modified_at"],
                    doc["created_by_faculty_id"],
                    folder_ids.get(doc["folder_id"]),
                    doc["is_from_academic_affairs"],
                ],
            )
            await client.query(
                "INSERT INTO dossier_doc (dossier_id, doc_id) VALUES ($1, $2)",
                [dest_id, inserted.rows[0]["id"]],
            )

    await with_transaction(carry)


def _folder_order(rows):
    by_id = {row["id"]: row for row in rows}

    def depth(row):
        seen = set()
        count = 0
        parent = row["parent_id"]

        while parent and parent in by_id and parent not in seen:
            seen.add(parent)
            count += 1
            parent = by_id[parent]["parent_id"]

        return count

    return sorted(rows, key=lambda row: (depth(row), row["id"]))
