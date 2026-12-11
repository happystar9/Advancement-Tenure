from app.db import query


def _submitted_by_office_sql(office, place_column):
    return f"""EXISTS (
      SELECT 1
      FROM doc_review dr
      JOIN response resp ON resp.id = dr.response_id
      JOIN faculty_office fo ON fo.faculty_id = resp.created_by_faculty_id
      WHERE dr.review_id = rv.id
        AND resp.is_submitted = TRUE
        AND resp.superseded_at IS NULL
        AND fo.office = '{office}'
        AND fo.ended_on IS NULL
        AND fo.{place_column} = cand.{place_column}
    )"""


RESPONSE_PROGRESS_SQL = f"""
  SELECT
    rv.id AS review_id,
    rv.lor_sent_candidate,
    rv.lor_sent_chair,
    rv.lor_sent_dean,
    EXISTS (
      SELECT 1
      FROM doc_review dr
      JOIN response resp ON resp.id = dr.response_id
      WHERE dr.review_id = rv.id
        AND resp.is_submitted = TRUE
        AND resp.superseded_at IS NULL
        AND resp.created_by_faculty_id = cand.id
    ) AS is_candidate_submitted,
    {_submitted_by_office_sql("department_chair", "department")} AS is_chair_submitted,
    {_submitted_by_office_sql("division_dean", "division")} AS is_dean_submitted
  FROM review rv
  JOIN dossier d ON d.id = rv.dossier_id
  JOIN faculty cand ON cand.id = d.faculty_id
  WHERE rv.lor_sent_at IS NOT NULL
"""


def _to_progress(row):
    return {
        "candidate": {"isSent": bool(row["lor_sent_candidate"]), "isSubmitted": bool(row["is_candidate_submitted"])},
        "chair": {"isSent": bool(row["lor_sent_chair"]), "isSubmitted": bool(row["is_chair_submitted"])},
        "dean": {"isSent": bool(row["lor_sent_dean"]), "isSubmitted": bool(row["is_dean_submitted"])},
    }


async def find_response_progress():
    result = await query(RESPONSE_PROGRESS_SQL, [])

    return {str(row["review_id"]): _to_progress(row) for row in result.rows}
