from app.db import query
from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql


REVIEW_SQL = f"""
SELECT
    reviews.*,
    (
        reviews.has_candidate_response
        AND reviews.has_chair_response
        AND reviews.has_dean_response
    ) AS has_response
FROM (
SELECT
    rv.id,
    rv.dossier_id,
    review_type.type,
    rv.target_rank,
    rv.date_started,
    rv.date_due,
    rv.letter_due_extended_to,
    rv.response_due_extended_to,
    rv.packet_due_extended_to,
    rv.lor_sent_candidate,
    rv.lor_sent_at,
    rv.fet_forward,
    rv.provost_forward,
    rv.at_forward,
    rv.at_changed_at,
    rv.pres_approve,
    rv.pres_changed_at,
    rv.bot_approve,
    rv.bot_changed_at,
    rv.ended_early_at,
    d.due_extended_to,
    d.aa_status,
    f.rank AS candidate_rank,
    f.first_hire_date AS employment_start_date,
    {tenure_reduction_sql()},
    EXISTS (
        SELECT 1
        FROM fac_review fr
        JOIN role r ON r.id = fr.role_id
        WHERE fr.review_id = rv.id
          AND r.name IN ('fet_lead', 'fet_member')
          AND fr.removed_at IS NULL
    ) AS has_fet,
    EXISTS (
        SELECT 1
        FROM doc_review dr
        JOIN response resp ON resp.id = dr.response_id
        WHERE dr.review_id = rv.id
          AND resp.is_submitted = TRUE
          AND resp.superseded_at IS NULL
          AND resp.created_by_faculty_id = d.faculty_id
    ) AS has_candidate_response,
    EXISTS (
        SELECT 1
        FROM doc_review dr
        JOIN response resp ON resp.id = dr.response_id
        JOIN faculty_office chair_office ON chair_office.faculty_id = resp.created_by_faculty_id
          AND chair_office.office = 'department_chair'
          AND chair_office.ended_on IS NULL
        JOIN faculty candidate ON candidate.id = d.faculty_id
        WHERE dr.review_id = rv.id
          AND resp.is_submitted = TRUE
          AND resp.superseded_at IS NULL
          AND chair_office.department = candidate.department
    ) AS has_chair_response,
    EXISTS (
        SELECT 1
        FROM doc_review dr
        JOIN response resp ON resp.id = dr.response_id
        JOIN faculty_office dean_office ON dean_office.faculty_id = resp.created_by_faculty_id
          AND dean_office.office = 'division_dean'
          AND dean_office.ended_on IS NULL
        JOIN faculty candidate ON candidate.id = d.faculty_id
        WHERE dr.review_id = rv.id
          AND resp.is_submitted = TRUE
          AND resp.superseded_at IS NULL
          AND dean_office.division = candidate.division
    ) AS has_dean_response
FROM dossier d
JOIN faculty f ON f.id = d.faculty_id
JOIN review rv ON rv.dossier_id = d.id
JOIN review_type ON review_type.id = rv.type_id
WHERE d.faculty_id = $1
) reviews
ORDER BY reviews.date_started DESC, reviews.id DESC
"""

OBSERVATION_SQL = """
SELECT co.id, co.course_observed, co.observed_on, co.status
FROM course_observation co
JOIN fac_review fr ON fr.id = co.fac_review_id
WHERE fr.review_id = $1
  AND co.status = 'submitted'
ORDER BY co.observed_on NULLS LAST, co.id
"""


def iso_date(value):
    if not value:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()[:10]

    return str(value)[:10]


def to_review(row, is_current):
    return {
        "id": row["id"],
        "dossierId": row.get("dossier_id"),
        "type": row["type"],
        "targetRank": row.get("target_rank"),
        "dateStarted": iso_date(row["date_started"]),
        "dateDue": iso_date(row["date_due"]),
        "isCurrent": is_current,
    }


def to_observation(row):
    return {
        "id": row["id"],
        "courseObserved": row["course_observed"],
        "observedOn": iso_date(row["observed_on"]),
        "status": row["status"],
    }


async def find_faculty_reviews(faculty_id):
    result = await query(REVIEW_SQL, [faculty_id])

    return result.rows


async def find_submitted_observations(review_id):
    result = await query(OBSERVATION_SQL, [review_id])

    return [to_observation(row) for row in result.rows]
