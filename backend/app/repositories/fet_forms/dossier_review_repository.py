from app.db import query


SELECT_SQL = """
  SELECT
    f.id AS faculty_id,
    TRIM(f.first_name || ' ' || f.last_name) AS name,
    r.name AS role_name,
    fr.dossier_reviewed_at,
    fr.comprehensive_prepared_at
  FROM fac_review fr
  JOIN faculty f ON f.id = fr.fac_id
  JOIN role r ON r.id = fr.role_id
  WHERE fr.review_id = $1
    AND r.name IN ('fet_lead', 'fet_member')
    AND fr.removed_at IS NULL
  ORDER BY r.name ASC, f.last_name, f.first_name
"""


async def find_dossier_review_marks(review_id):
    result = await query(SELECT_SQL, [review_id])

    return result.rows


PREPARE_COLUMNS = {
    "observations": "dossier_reviewed_at",
    "comprehensive": "comprehensive_prepared_at",
}


async def save_prepare_step(client, fac_review_id, step):
    column = PREPARE_COLUMNS[step]

    await client.query(
        f"""UPDATE fac_review
     SET {column} = COALESCE({column}, NOW())
     WHERE id = $1""",
        [fac_review_id],
    )
