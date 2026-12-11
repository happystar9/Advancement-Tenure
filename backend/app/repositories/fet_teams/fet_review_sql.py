from app.lib.fet_forms.recommendation_letter import (
    LETTER_ALL_AGREED_SQL as LETTER_ALL_AGREED_SQL,
)
from app.lib.fet_forms.recommendation_letter import LETTER_SENT_SQL as LETTER_SENT_SQL
from app.lib.fet_forms.recommendation_letter import (
    LETTER_AUTHOR_SQL as LETTER_AUTHOR_SQL,
)
from app.lib.fet_forms.recommendation_letter import (
    LETTER_EXISTS_SQL as LETTER_EXISTS_SQL,
)

HAS_FET_SQL = """
  EXISTS (
    SELECT 1
    FROM fac_review fr
    JOIN role r ON r.id = fr.role_id
    WHERE fr.review_id = rv.id
      AND r.name IN ('fet_lead', 'fet_member')
      AND fr.removed_at IS NULL
  )
"""

# $2 is an optional faculty id; when set, only reviews where that person is on the team with access still open match.
ON_TEAM_SQL = """
  (
    $2::int IS NULL
    OR EXISTS (
      SELECT 1
      FROM fac_review mine
      JOIN role mine_role ON mine_role.id = mine.role_id
      WHERE mine.review_id = rv.id
        AND mine.fac_id = $2::int
        AND mine_role.name IN ('fet_lead', 'fet_member')
        AND mine.removed_at IS NULL
        AND mine.access_ends_at > NOW()
    )
  )
"""

OBSERVATION_COUNT_SQL = """
  (
    SELECT COUNT(*)
    FROM course_observation co
    JOIN fac_review fr ON fr.id = co.fac_review_id
    WHERE fr.review_id = rv.id
      AND co.status = 'submitted'
  )
"""

HAS_RESPONSE_SQL = """
  EXISTS (
    SELECT 1
    FROM doc_review dr
    JOIN response resp ON resp.id = dr.response_id
    WHERE dr.review_id = rv.id
      AND resp.is_submitted = TRUE
      AND resp.superseded_at IS NULL
  )
"""

CHAIR_JOIN_SQL = """
  LEFT JOIN LATERAL (
    SELECT TRIM(ch.first_name || ' ' || ch.last_name) AS name
    FROM faculty_office chair_office
    JOIN faculty ch ON ch.id = chair_office.faculty_id
    WHERE chair_office.office = 'department_chair'
      AND chair_office.ended_on IS NULL
      AND chair_office.department = f.department
    LIMIT 1
  ) chair ON TRUE
"""
