"""Everyone an email about one review can go to: the candidate, their department chair and
division dean, and the FET."""

from app.db import query
from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql

REVIEW_SQL = f"""SELECT rv.id, rv.date_started, rv.date_due, rv.target_rank, rv.lor_sent_at, rv.lor_revised_at,
       rv.letter_due_extended_to, rv.response_due_extended_to, rv.packet_due_extended_to,
       rv.fet_forward, rv.at_forward, rv.at_changed_at, rv.provost_forward, rv.provost_changed_at,
       rv.pres_approve, rv.pres_changed_at, rv.bot_approve, rv.bot_changed_at, rv.at_recommend,
       rv.ended_early_at,
       rt.type AS review_type,
       d.id AS dossier_id, d.aa_status, d.submitted_at, d.due_extended_to,
       cand.id AS candidate_id, cand.first_name, cand.last_name, cand.email,
       cand.department, cand.division, cand.rank AS candidate_rank,
       cand.first_hire_date AS employment_start_date,
       {tenure_reduction_sql("cand")}
FROM review rv
JOIN review_type rt ON rt.id = rv.type_id
LEFT JOIN dossier d ON d.id = rv.dossier_id
LEFT JOIN faculty cand ON cand.id = d.faculty_id
WHERE rv.id = $1"""

OFFICE_SQL = """SELECT f.id, f.first_name, f.last_name, f.email, fo.office
FROM faculty_office fo
JOIN faculty f ON f.id = fo.faculty_id
WHERE fo.ended_on IS NULL
  AND ((fo.office = 'department_chair' AND fo.department = $1)
    OR (fo.office = 'division_dean' AND fo.division = $2))
ORDER BY f.last_name, f.first_name"""

FET_SQL = """SELECT fr.id AS fac_review_id, f.id, f.first_name, f.last_name, f.email, r.name AS role_name,
       fr.lor_approval_status, fr.form_d_ack_status, fr.access_ends_at,
       (SELECT COUNT(*) FROM course_observation co
         WHERE co.fac_review_id = fr.id AND co.status = 'submitted') AS observations_submitted
FROM fac_review fr
JOIN faculty f ON f.id = fr.fac_id
JOIN role r ON r.id = fr.role_id
WHERE fr.review_id = $1
  AND fr.removed_at IS NULL
  AND r.name IN ('fet_lead', 'fet_member')
ORDER BY (r.name = 'fet_lead') DESC, f.last_name, f.first_name"""

GROUP_REVIEW_SUBMITTED_SQL = """SELECT EXISTS (
    SELECT 1 FROM comprehensive_review WHERE review_id = $1 AND kind = 'group' AND status = 'submitted'
) AS is_submitted"""


def _person(row):
    return {
        "id": row["id"],
        "firstName": row["first_name"],
        "lastName": row["last_name"],
        "email": row["email"],
    }


# Pass the transaction client when called inside a transaction, so the reads see its writes.
async def find_review_people(review_id, client=None):
    """The review row plus candidate, chairs, deans and FET members, or None."""
    run_query = client.query if client else query
    result = await run_query(REVIEW_SQL, [review_id])

    if not result.rows:
        return None

    review = result.rows[0]
    offices = (await run_query(OFFICE_SQL, [review["department"], review["division"]])).rows
    fet = (await run_query(FET_SQL, [review_id])).rows
    candidate = {**_person({**review, "id": review["candidate_id"]}), "department": review["department"]}

    return {
        "review": review,
        "candidate": candidate if review["candidate_id"] else None,
        "chairs": [_person(row) for row in offices if row["office"] == "department_chair"],
        "deans": [_person(row) for row in offices if row["office"] == "division_dean"],
        "fet": [
            {
                **_person(row),
                "facReviewId": row["fac_review_id"],
                "isLead": row["role_name"] == "fet_lead",
                "letterMark": row["lor_approval_status"],
                "formDMark": row["form_d_ack_status"],
                "accessEndsAt": row["access_ends_at"],
                "observationsSubmitted": row["observations_submitted"],
            }
            for row in fet
        ],
    }


async def is_group_review_submitted(review_id):
    return bool((await query(GROUP_REVIEW_SUBMITTED_SQL, [review_id])).rows[0]["is_submitted"])


OPEN_REVIEWS_SQL = """SELECT rv.id
FROM review rv
JOIN review_type rt ON rt.id = rv.type_id
WHERE rv.ended_early_at IS NULL
  AND rv.dossier_id IS NOT NULL
  AND rt.type = ANY($1)
  AND (rv.at_forward IS DISTINCT FROM TRUE OR rv.provost_forward IS NULL OR rv.pres_approve IS NULL)
ORDER BY rv.id"""

PROGRESS_SQL = """SELECT
  (SELECT MAX(doc.updated_at)
     FROM doc_review dr
     JOIN doc ON doc.id = dr.doc_id
     JOIN dossier_category dc ON dc.id = doc.category_id
    WHERE dr.review_id = $1 AND dc.label = $2) AS letter_uploaded_at,
  (SELECT submitted_at FROM comprehensive_review
    WHERE review_id = $1 AND kind = 'group' AND status = 'submitted') AS comprehensive_submitted_at,
  ARRAY(SELECT DISTINCT resp.created_by_faculty_id
          FROM response resp
          JOIN doc_review dr ON dr.response_id = resp.id
         WHERE dr.review_id = $1 AND resp.is_submitted = TRUE AND resp.superseded_at IS NULL) AS responder_ids"""


async def find_open_review_ids(review_types):
    """FET reviews that may still be in progress: not ended early and not fully decided.
    The reminder run drops the ones with a final decision by the shared rule."""
    return [row["id"] for row in (await query(OPEN_REVIEWS_SQL, [list(review_types)])).rows]


async def find_review_progress(review_id, letter_category):
    """When the letter was last uploaded, when the group Comprehensive Review was submitted,
    and who has submitted a response to the letter."""
    row = (await query(PROGRESS_SQL, [review_id, letter_category])).rows[0]

    return {
        "letterUploadedAt": row["letter_uploaded_at"],
        "comprehensiveSubmittedAt": row["comprehensive_submitted_at"],
        "responderIds": set(row["responder_ids"] or []),
    }


DEANS_SQL = """SELECT f.id, f.first_name, f.last_name, f.email, fo.division
FROM faculty_office fo
JOIN faculty f ON f.id = fo.faculty_id
WHERE fo.office = 'division_dean' AND fo.ended_on IS NULL
ORDER BY f.last_name, f.first_name"""


async def find_deans_by_division():
    """{division: [dean]} for every current division dean."""
    deans = {}

    for row in (await query(DEANS_SQL)).rows:
        deans.setdefault(row["division"], []).append(_person(row))

    return deans
