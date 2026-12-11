from app.db import query
from app.lib.dossiers.aa_review import aa_cleared_sql

# A dossier is ready for its review folder once it is submitted and Academic Affairs has
# approved it (or the review type skips that approval).
_READY_SQL = f"""
  SELECT
    rv.id AS review_id,
    rv.dossier_id,
    rv.date_started,
    review_type.type AS review_type,
    d.faculty_id
  FROM review rv
  JOIN review_type ON review_type.id = rv.type_id
  JOIN dossier d ON d.id = rv.dossier_id
  WHERE d.submitted_at IS NOT NULL
    AND {aa_cleared_sql("rv", "d")}
    AND rv.dossier_copied_at IS NULL
"""


async def find_review_to_copy(review_id):
    result = await query(f"{_READY_SQL} AND rv.id = $1", [review_id])

    return result.rows[0] if result.rows else None


async def find_reviews_to_copy(dossier_id):
    result = await query(f"{_READY_SQL} AND rv.dossier_id = $1 ORDER BY rv.id", [dossier_id])

    return result.rows


async def find_dossier_file_paths(dossier_id):
    result = await query(
        """SELECT doc.file_path
     FROM dossier_doc
     JOIN doc ON doc.id = dossier_doc.doc_id
     WHERE dossier_doc.dossier_id = $1
     ORDER BY doc.id""",
        [dossier_id],
    )

    return [row["file_path"] for row in result.rows if row.get("file_path")]


async def mark_dossier_copied(review_id):
    await query(
        "UPDATE review SET dossier_copied_at = NOW() WHERE id = $1 AND dossier_copied_at IS NULL",
        [review_id],
    )


async def clear_dossier_copies(dossier_id):
    result = await query(
        """UPDATE review rv
     SET dossier_copied_at = NULL
     FROM review_type, dossier d
     WHERE rv.dossier_id = $1
       AND rv.dossier_copied_at IS NOT NULL
       AND review_type.id = rv.type_id
       AND d.id = rv.dossier_id
     RETURNING
       rv.id AS review_id,
       rv.date_started,
       review_type.type AS review_type,
       d.faculty_id""",
        [dossier_id],
    )

    return result.rows
