from app.db import query, with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_delete import remove_replaced_doc
from app.repositories.fet_forms.form_doc_repository import mark_doc_submitted
from app.repositories.fet_forms.observation_evidence_repository import (
    EVIDENCE_SQL,
    mark_evidence_submitted,
)
from app.repositories.row_values import prop

SELECT_SQL = f"""
  SELECT
    co.id,
    co.fac_review_id,
    co.source,
    co.status,
    co.payload,
    co.doc_id,
    co.form_type,
    co.course_observed,
    co.observed_on,
    co.submitted_at,
    co.created_at,
    co.updated_at,
    co.created_by_faculty_id,
    co.updated_by_faculty_id,
    fr.review_id,
    fr.fac_id AS observer_faculty_id,
    fr.removed_at IS NOT NULL AS is_observer_removed,
    TRIM(observer.first_name || ' ' || observer.last_name) AS observer_name,
    {EVIDENCE_SQL} AS evidence
  FROM course_observation co
  JOIN fac_review fr ON fr.id = co.fac_review_id
  JOIN faculty observer ON observer.id = fr.fac_id
"""


async def find_by_review_id(review_id):
    result = await query(
        f"""{SELECT_SQL}
     WHERE fr.review_id = $1
     ORDER BY co.created_at ASC, co.id ASC""",
        [review_id],
    )

    return result.rows


async def find_by_id(id):
    result = await query(f"{SELECT_SQL} WHERE co.id = $1", [id])

    return result.rows[0] if result.rows else None


async def insert_draft(
    fac_review_id,
    source,
    payload,
    doc_id,
    course_observed,
    observed_on,
    actor_id,
    form_type="c1",
):
    result = await query(
        """INSERT INTO course_observation (
        fac_review_id, source, status, payload, doc_id, form_type,
        course_observed, observed_on,
        created_by_faculty_id, updated_by_faculty_id
     )
     VALUES ($1, $2, 'draft', $3, $4, $5, $6, $7, $8, $8)
     RETURNING id""",
        [
            fac_review_id,
            source,
            payload,
            doc_id,
            form_type,
            course_observed,
            observed_on,
            actor_id,
        ],
    )

    return await find_by_id(result.rows[0]["id"])


async def _lock_doc_id(client, id):
    result = await client.query(
        "SELECT doc_id FROM course_observation WHERE id = $1 FOR UPDATE",
        [id],
    )

    return result.rows[0]["doc_id"] if result.rows else None


async def update_draft(
    id,
    source,
    payload,
    doc_id,
    course_observed,
    observed_on,
    actor_id,
    form_type="c1",
):
    """Saves the draft and deletes the doc it replaced. Returns {"row", "unusedPaths"}."""

    async def write(client):
        old_doc_id = await _lock_doc_id(client, id)

        await client.query(
            """UPDATE course_observation
       SET source = $1,
           payload = $2,
           doc_id = $3,
           form_type = $4,
           course_observed = $5,
           observed_on = $6,
           status = 'draft',
           submitted_at = NULL,
           updated_at = NOW(),
           updated_by_faculty_id = $7
       WHERE id = $8""",
            [source, payload, doc_id, form_type, course_observed, observed_on, actor_id, id],
        )

        return await remove_replaced_doc(client, old_doc_id, doc_id)

    unused_paths = await with_transaction(write)

    return {"row": await find_by_id(id), "unusedPaths": unused_paths}


async def delete_draft(id):
    """Deletes the draft and its doc. Returns {"unusedPaths"}."""

    async def remove(client):
        old_doc_id = await _lock_doc_id(client, id)
        deleted = await client.query(
            """DELETE FROM course_observation
       WHERE id = $1
         AND status = 'draft'
       RETURNING id""",
            [id],
        )

        if not deleted.rows:
            return []

        return await remove_replaced_doc(client, old_doc_id)

    return {"unusedPaths": await with_transaction(remove)}


async def submit_row(existing, actor_id):
    async def submit(client):
        result = await client.query(
            """UPDATE course_observation
       SET status = 'submitted',
           submitted_at = NOW(),
           updated_at = NOW(),
           updated_by_faculty_id = $1
       WHERE id = $2 AND status = 'draft'
       RETURNING id, doc_id""",
            [actor_id, prop(existing, "id")],
        )

        if not result.rows:
            raise HttpError(409, "The observation is no longer a draft")

        row = result.rows[0]

        await mark_doc_submitted(client, row.get("doc_id"))
        await mark_evidence_submitted(client, row["id"])

    await with_transaction(submit)
    submitted = await find_by_id(prop(existing, "id"))

    if submitted is None:
        raise HttpError(404, "Course observation not found")

    return submitted


async def find_draft_ids_for_member(review_id, faculty_id):
    result = await query(
        """SELECT co.id
     FROM course_observation co
     JOIN fac_review fr ON fr.id = co.fac_review_id
     WHERE fr.review_id = $1
       AND fr.fac_id = $2
       AND co.status = 'draft'""",
        [review_id, faculty_id],
    )

    return [row["id"] for row in result.rows]
