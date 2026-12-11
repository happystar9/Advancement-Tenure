from app.db import query


SELECT_SQL = """
  SELECT
    f.id AS faculty_id,
    TRIM(f.first_name || ' ' || f.last_name) AS name,
    r.name AS role_name,
    fr.form_d_ack_status,
    fr.form_d_ack_at,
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


async def find_form_d_acknowledgments(review_id):
    result = await query(SELECT_SQL, [review_id])

    return result.rows


# Locks the review and its comprehensive review so a reopen or a mark cannot change them mid-send.
async def lock_form_d_for_letter_share(client, review_id):
    await client.query("SELECT id FROM review WHERE id = $1 FOR UPDATE", [review_id])
    review = await client.query(
        """SELECT status FROM comprehensive_review
           WHERE review_id = $1 AND kind = 'group' FOR UPDATE""",
        [review_id],
    )
    acknowledgments = await client.query(SELECT_SQL, [review_id])

    return {
        "status": review.rows[0]["status"] if review.rows else None,
        "acknowledgments": acknowledgments.rows,
    }


async def clear_form_d_acks(client, review_id):
    await client.query(
        """UPDATE fac_review
     SET form_d_ack_status = NULL,
         form_d_ack_at = NULL
     WHERE review_id = $1
       AND removed_at IS NULL
       AND role_id IN (
         SELECT id FROM role WHERE name IN ('fet_lead', 'fet_member')
       )""",
        [review_id],
    )


async def save_form_d_ack(client, fac_review_id, status):
    await client.query(
        """UPDATE fac_review
     SET form_d_ack_status = $1::boolean,
         form_d_ack_at = CASE WHEN $1::boolean IS NULL THEN NULL ELSE NOW() END
     WHERE id = $2""",
        [status, fac_review_id],
    )


async def acknowledge_submitting_lead(client, review_id, actor_id):
    await client.query(
        """UPDATE fac_review
     SET form_d_ack_status = TRUE,
         form_d_ack_at = NOW()
     WHERE review_id = $1
       AND fac_id = $2
       AND removed_at IS NULL
       AND role_id IN (
         SELECT id FROM role WHERE name = 'fet_lead'
       )""",
        [review_id, actor_id],
    )
