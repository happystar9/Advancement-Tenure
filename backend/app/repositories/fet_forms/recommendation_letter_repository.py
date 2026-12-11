from app.db import query, with_transaction
from app.lib.fet_forms.recommendation_letter import LETTER_CATEGORY
from app.repositories.fet_forms.review_doc_repository import (
    attach_review_doc,
    remove_review_doc,
    replace_review_doc_file,
)
from app.repositories.row_values import prop

LETTER_SELECT_SQL = """
  SELECT
    doc.id,
    dr.review_id,
    doc.id AS doc_id,
    doc.name AS doc_name,
    doc.updated_at,
    doc.file_path,
    TRIM(author.first_name || ' ' || author.last_name) AS uploaded_by
  FROM doc_review dr
  JOIN doc ON doc.id = dr.doc_id
  JOIN dossier_category dc ON dc.id = doc.category_id
  JOIN faculty author ON author.id = doc.updated_by_faculty_id
  WHERE dr.review_id = $1
    AND dc.label = $2
  ORDER BY doc.updated_at DESC, doc.id DESC
  LIMIT 1
"""


async def find_by_review_id(review_id):
    result = await query(LETTER_SELECT_SQL, [review_id, LETTER_CATEGORY])

    return result.rows[0] if result.rows else None


async def _reset_letter_review(client, review_id):
    await mark_letter_revised(client, review_id)
    await clear_letter_marks(client, review_id)
    await clear_letter_share(client, review_id)


async def save_letter(review_id, doc_id, actor_id, existing, name, file_path):
    async def write_letter(client):
        if existing:
            await replace_review_doc_file(
                client,
                prop(existing, "doc_id"),
                name,
                file_path,
                actor_id,
            )
            await _reset_letter_review(client, review_id)
        else:
            await attach_review_doc(client, review_id, doc_id, actor_id)

        await ack_letter_lead(client, review_id)

    await with_transaction(write_letter)

    return await find_by_review_id(review_id)


async def delete_letter(review_id):
    existing = await find_by_review_id(review_id)

    if not existing:
        return None

    doc_id = prop(existing, "doc_id")

    async def reset_letter_review(client):
        await _reset_letter_review(client, review_id)

    unused_paths = await remove_review_doc(
        review_id, doc_id, prop(existing, "file_path"), reset_letter_review,
    )

    return {"docId": doc_id, "unusedPaths": unused_paths}


AGREEMENT_SELECT_SQL = """
  SELECT
    f.id AS faculty_id,
    TRIM(f.first_name || ' ' || f.last_name) AS name,
    r.name AS role_name,
    fr.lor_approval_status,
    fr.lor_approval_decided_at,
    -- Matches find_assignment_roles: without an open window the member cannot mark.
    NOT COALESCE(fr.access_ends_at > NOW(), FALSE) AS is_access_ended
  FROM fac_review fr
  JOIN faculty f ON f.id = fr.fac_id
  JOIN role r ON r.id = fr.role_id
  WHERE fr.review_id = $1
    AND r.name IN ('fet_lead', 'fet_member')
    AND fr.removed_at IS NULL
  ORDER BY r.name ASC, f.last_name, f.first_name
"""


async def find_letter_agreements(review_id):
    result = await query(AGREEMENT_SELECT_SQL, [review_id])

    return result.rows


async def clear_letter_marks(client, review_id):
    await client.query(
        """UPDATE fac_review
     SET lor_approval_status = NULL,
         lor_approval_decided_at = NULL
     WHERE review_id = $1
       AND removed_at IS NULL
       AND role_id IN (
         SELECT id FROM role WHERE name IN ('fet_lead', 'fet_member')
       )""",
        [review_id],
    )


async def save_letter_mark(client, fac_review_id, status):
    await client.query(
        """UPDATE fac_review
     SET lor_approval_status = $1::boolean,
         lor_approval_decided_at = CASE WHEN $1::boolean IS NULL THEN NULL ELSE NOW() END
     WHERE id = $2""",
        [status, fac_review_id],
    )


async def ack_letter_lead(client, review_id):
    await client.query(
        """UPDATE fac_review
     SET lor_approval_status = TRUE,
         lor_approval_decided_at = NOW()
     WHERE review_id = $1
       AND removed_at IS NULL
       AND role_id = (SELECT id FROM role WHERE name = 'fet_lead')""",
        [review_id],
    )


async def mark_letter_revised(client, review_id):
    shared = await client.query(
        "SELECT lor_sent_at FROM review WHERE id = $1 FOR UPDATE",
        [review_id],
    )

    if not shared.rows or shared.rows[0].get("lor_sent_at") is None:
        return False

    await client.query(
        "UPDATE review SET lor_revised_at = NOW() WHERE id = $1",
        [review_id],
    )
    await client.query(
        """UPDATE response
     SET superseded_at = NOW()
     WHERE superseded_at IS NULL
       AND id IN (
         SELECT dr.response_id
         FROM doc_review dr
         WHERE dr.review_id = $1
           AND dr.response_id IS NOT NULL
       )""",
        [review_id],
    )

    return True


async def find_letter_share(review_id):
    result = await query(
        """SELECT lor_sent_at, lor_revised_at, lor_sent_candidate, lor_sent_chair, lor_sent_dean
     FROM review
     WHERE id = $1""",
        [review_id],
    )

    return result.rows[0] if result.rows else None


async def clear_letter_share(client, review_id):
    await client.query(
        """UPDATE review
     SET lor_sent_at = NULL,
         lor_sent_candidate = FALSE,
         lor_sent_chair = FALSE,
         lor_sent_dean = FALSE,
         updated_at = NOW()
     WHERE id = $1""",
        [review_id],
    )


async def save_letter_share(client, review_id, flags, actor_id):
    await client.query(
        """UPDATE review
     SET lor_sent_at = NOW(),
         lor_sent_candidate = $1,
         lor_sent_chair = $2,
         lor_sent_dean = $3,
         updated_at = NOW(),
         updated_by_faculty_id = $4
     WHERE id = $5""",
        [
            prop(flags, "candidate"),
            prop(flags, "chair"),
            prop(flags, "dean"),
            actor_id,
            review_id,
        ],
    )
