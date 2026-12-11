from app.db import with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_delete import released_paths, remove_docs
from app.repositories.dossiers.dossier_lookup import find_doc_type_id
from app.repositories.fet_forms.review_form_repository import (
    find_category_id_by_label,
)

EVIDENCE_SQL = """
  COALESCE((
    SELECT json_agg(
      json_build_object(
        'id', ev.id,
        'criterionIndex', ev.criterion_index,
        'docId', ev.doc_id,
        'name', ev_doc.name
      )
      ORDER BY ev.id
    )
    FROM course_observation_evidence ev
    JOIN doc ev_doc ON ev_doc.id = ev.doc_id
    WHERE ev.course_observation_id = co.id
  ), '[]'::json)
"""


# Evidence docs stay out of dossier_doc so drafts never show in the candidate's dossier.
async def insert_evidence(
    observation_id,
    criterion_index,
    candidate_faculty_id,
    actor_id,
    category_label,
    name,
    doc_type,
    file_path,
):
    category_id = await find_category_id_by_label(category_label)
    doc_type_id = await find_doc_type_id(doc_type)

    if not category_id:
        raise HttpError(500, "Document category is missing")

    if not doc_type_id:
        raise HttpError(400, "File type is not allowed")

    async def insert(client):
        inserted = await client.query(
            """INSERT INTO doc (
          doctype_id, category_id, faculty_id, name, file_path,
          is_submitted, created_by_faculty_id, updated_by_faculty_id
       )
       VALUES ($1, $2, $3, $4, $5, FALSE, $6, $6)
       RETURNING id""",
            [doc_type_id, category_id, candidate_faculty_id, name, file_path, actor_id],
        )

        await client.query(
            """INSERT INTO course_observation_evidence (
          course_observation_id, criterion_index, doc_id, created_by_faculty_id
       )
       VALUES ($1, $2, $3, $4)""",
            [observation_id, criterion_index, inserted.rows[0]["id"], actor_id],
        )

    await with_transaction(insert)


async def _remove_evidence_rows(client, observation_id, evidence_id=None):
    found = await client.query(
        """SELECT ev.id, ev.doc_id, doc.file_path
     FROM course_observation_evidence ev
     JOIN doc ON doc.id = ev.doc_id
     WHERE ev.course_observation_id = $1
       AND ($2::int IS NULL OR ev.id = $2)
     FOR UPDATE OF ev""",
        [observation_id, evidence_id],
    )

    if not found.rows:
        return []

    await client.query(
        "DELETE FROM course_observation_evidence WHERE id = ANY($1::int[])",
        [[row["id"] for row in found.rows]],
    )
    await remove_docs(client, [row["doc_id"] for row in found.rows])

    return await released_paths(client, [row["file_path"] for row in found.rows])


async def delete_evidence(observation_id, evidence_id):
    async def remove(client):
        exists = await client.query(
            """SELECT 1
         FROM course_observation_evidence
         WHERE id = $1 AND course_observation_id = $2""",
            [evidence_id, observation_id],
        )

        if not exists.rows:
            raise HttpError(404, "Evidence not found")

        return await _remove_evidence_rows(client, observation_id, evidence_id)

    return await with_transaction(remove)


async def delete_all_evidence(observation_id):
    async def remove(client):
        return await _remove_evidence_rows(client, observation_id)

    return await with_transaction(remove)


async def mark_evidence_submitted(client, observation_id):
    await client.query(
        """UPDATE doc
     SET is_submitted = TRUE,
         updated_at = NOW()
     WHERE id IN (
       SELECT doc_id
       FROM course_observation_evidence
       WHERE course_observation_id = $1
     )""",
        [observation_id],
    )
