from app.db import query

# Every stored SharePoint file path, with the faculty member whose folder it belongs in.
_OWNED_PATHS_SQL = """
  SELECT 'doc' AS source, doc.id AS row_id, doc.faculty_id, doc.file_path AS path
  FROM doc
  UNION ALL
  SELECT 'synopsis', review.id, dossier.faculty_id, review.at_synopsis_pdf_path
  FROM review
  JOIN dossier ON dossier.id = review.dossier_id
  UNION ALL
  SELECT 'comprehensive', comprehensive_review.id, dossier.faculty_id, comprehensive_review.pdf_path
  FROM comprehensive_review
  JOIN review ON review.id = comprehensive_review.review_id
  JOIN dossier ON dossier.id = review.dossier_id
  UNION ALL
  SELECT 'observation', course_observation.id, dossier.faculty_id, course_observation.pdf_path
  FROM course_observation
  JOIN fac_review ON fac_review.id = course_observation.fac_review_id
  JOIN review ON review.id = fac_review.review_id
  JOIN dossier ON dossier.id = review.dossier_id
"""

# A path shared by two people (only seed data does this) is left where it is.
_MISFILED_SQL = f"""
  WITH owned AS ({_OWNED_PATHS_SQL})
  SELECT owned.source, owned.row_id, owned.faculty_id, owned.path
  FROM owned
  JOIN faculty ON faculty.id = owned.faculty_id
  WHERE POSITION('/' IN owned.path) > 1
    AND (
        faculty.storage_folder IS NULL
        OR LEFT(LOWER(owned.path), LENGTH(faculty.storage_folder) + 1) <> LOWER(faculty.storage_folder) || '/'
    )
    AND NOT EXISTS (
        SELECT 1 FROM owned other
        WHERE other.path = owned.path AND other.faculty_id <> owned.faculty_id
    )
  ORDER BY owned.faculty_id, owned.source, owned.row_id
"""

_UPDATE_PATH_SQL = {
    "doc": "UPDATE doc SET file_path = $1, updated_at = NOW() WHERE id = $2 AND file_path = $3",
    "synopsis": "UPDATE review SET at_synopsis_pdf_path = $1 WHERE id = $2 AND at_synopsis_pdf_path = $3",
    "comprehensive": "UPDATE comprehensive_review SET pdf_path = $1 WHERE id = $2 AND pdf_path = $3",
    "observation": "UPDATE course_observation SET pdf_path = $1 WHERE id = $2 AND pdf_path = $3",
}


async def find_misfiled_paths():
    """Stored files that are not under their owner's own folder."""
    result = await query(_MISFILED_SQL)

    return result.rows


async def has_stored_paths_under(folder):
    result = await query(
        f"""WITH owned AS ({_OWNED_PATHS_SQL})
     SELECT EXISTS (
         SELECT 1 FROM owned
         WHERE LEFT(LOWER(owned.path), LENGTH($1) + 1) = LOWER($1) || '/'
     ) AS has_paths""",
        [folder],
    )

    return bool(result.rows and result.rows[0]["has_paths"])


async def update_stored_path(source, row_id, old_path, new_path):
    await query(_UPDATE_PATH_SQL[source], [new_path, row_id, old_path])


async def requeue_faculty_reviews(faculty_id):
    """Shares each review folder again and copies the dossier into it again, at the person's own folder."""
    await query(
        """UPDATE review_folder_grant
     SET should_resync = TRUE
     WHERE review_id IN (
         SELECT review.id FROM review JOIN dossier ON dossier.id = review.dossier_id
         WHERE dossier.faculty_id = $1
     )""",
        [faculty_id],
    )
    await query(
        """UPDATE review
     SET dossier_copied_at = NULL
     WHERE dossier_copied_at IS NOT NULL
       AND dossier_id IN (SELECT id FROM dossier WHERE faculty_id = $1)""",
        [faculty_id],
    )
