from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.people.advancement_eligibility import advancement_eligibility
from app.lib.people.advancement_timeline import advancement_timeline, rank_since_label
from app.lib.school_zone import school_today
from app.lib.table.final_decision import decision_fields, has_final_decision
from app.repositories.academic_terms import load_academic_semesters


ADVANCEMENT_PREFERENCE_SQL = """
    SELECT f.id, f.rank, f.advancement_opt_in, f.advancement_opt_in_changed_at,
           f.rank_started_on, f.first_hire_date, f.has_terminal_degree, f.tenure_status,
           (
               SELECT COALESCE(ARRAY_AGG(rv.date_started ORDER BY rv.date_started), ARRAY[]::date[])
               FROM dossier d
               JOIN review rv ON rv.dossier_id = d.id
               JOIN review_type rt ON rt.id = rv.type_id
               WHERE d.faculty_id = f.id
                 AND rt.type IN ('advancement', 'advancement_+_tenure', 'advancement_+_interim')
           ) AS advancement_application_dates,
           EXISTS (
               SELECT 1
               FROM dossier d
               JOIN review rv ON rv.dossier_id = d.id
               JOIN review_type rt ON rt.id = rv.type_id
               LEFT JOIN comprehensive_review cr ON cr.review_id = rv.id AND cr.kind = 'group'
               WHERE d.faculty_id = f.id
                 AND rt.type = 'annual'
                 AND cr.status IS DISTINCT FROM 'submitted'
           ) AS has_open_annual_review,
           (
               SELECT COALESCE(JSON_AGG(JSON_BUILD_OBJECT(
                   'review_type', rt.type,
                   'ended_early_at', rv.ended_early_at,
                   'at_forward', rv.at_forward,
                   'at_changed_at', rv.at_changed_at,
                   'pres_approve', rv.pres_approve,
                   'pres_changed_at', rv.pres_changed_at,
                   'bot_approve', rv.bot_approve,
                   'bot_changed_at', rv.bot_changed_at
               )), '[]'::json)
               FROM dossier d
               JOIN review rv ON rv.dossier_id = d.id
               JOIN review_type rt ON rt.id = rv.type_id
               WHERE d.faculty_id = f.id
                 AND rt.type <> 'annual'
           ) AS decision_reviews
    FROM faculty f
    WHERE f.id = $1
"""


def is_in_review(row, semesters=None, today=None):
    """An annual review is over once its group comprehensive review is submitted. Every other
    review is over once it has a final decision, by the shared rule in has_final_decision."""
    if row.get("has_open_annual_review"):
        return True

    current = today or school_today()

    return any(
        not has_final_decision(decision_fields(review), semesters or (), current)
        for review in row.get("decision_reviews") or []
    )


def preference_dto(row, semesters=None, today=None):
    changed_at = row.get("advancement_opt_in_changed_at")
    rank_started_on = row.get("rank_started_on") or row.get("first_hire_date")
    eligibility = advancement_eligibility(
        rank=row["rank"],
        rank_started_on=rank_started_on,
        has_terminal_degree=bool(row.get("has_terminal_degree")),
        tenure_status=row.get("tenure_status"),
        wants_advancement=row.get("advancement_opt_in"),
        application_dates=row.get("advancement_application_dates"),
        semesters=semesters,
    )
    timeline = advancement_timeline(
        rank=row["rank"],
        rank_started_on=rank_started_on,
        status=eligibility["status"],
        eligible_on=eligibility["eligibleOn"],
        applied_on=changed_at if row.get("advancement_opt_in") is True else None,
        semesters=semesters,
    )

    return {
        "facultyId": row["id"],
        "isEligible": eligibility["isEligible"],
        "isHighestRank": eligibility["isHighestRank"],
        "status": eligibility["status"],
        "targetRank": eligibility["targetRank"],
        "targetRankLabel": eligibility["targetRankLabel"],
        "currentRankLabel": eligibility["currentRankLabel"],
        "rankSince": rank_since_label(rank_started_on),
        "timeline": timeline,
        "eligibleOn": eligibility["eligibleOn"],
        "reason": eligibility["reason"],
        "message": eligibility["message"],
        "wantsAdvancement": row.get("advancement_opt_in"),
        "isInReview": is_in_review(row, semesters, today),
        "changedAt": changed_at.isoformat() if changed_at else None,
    }


async def find_advancement_preference(faculty_id):
    result = await query(ADVANCEMENT_PREFERENCE_SQL, [faculty_id])
    return preference_dto(result.rows[0], await load_academic_semesters()) if result.rows else None


async def save_advancement_preference(faculty_id, wants_advancement):
    semesters = await load_academic_semesters()

    async def write(client):
        await client.query("SELECT id FROM faculty WHERE id = $1 FOR UPDATE", [faculty_id])
        result = await client.query(ADVANCEMENT_PREFERENCE_SQL, [faculty_id])
        if not result.rows:
            raise HttpError(404, "Faculty not found")

        current = preference_dto(result.rows[0], semesters)
        if current["isInReview"]:
            raise HttpError(409, "Advancement preferences can only be changed between reviews")
        if current["wantsAdvancement"] is wants_advancement:
            return current
        if wants_advancement and not current["isEligible"]:
            raise HttpError(409, "You are not currently eligible for rank advancement")

        await client.query(
            """UPDATE faculty
               SET advancement_opt_in = $2, advancement_opt_in_changed_at = NOW()
               WHERE id = $1""",
            [faculty_id, wants_advancement],
        )
        updated = await client.query(ADVANCEMENT_PREFERENCE_SQL, [faculty_id])
        return preference_dto(updated.rows[0], semesters)

    return await with_transaction(write)


async def require_advancement_opt_in(client, faculty_id, review_id=None):
    if review_id:
        existing = await client.query(
            """SELECT rt.type
               FROM review rv
               JOIN review_type rt ON rt.id = rv.type_id
               JOIN dossier d ON d.id = rv.dossier_id
               WHERE rv.id = $1 AND d.faculty_id = $2""",
            [review_id, faculty_id],
        )
        if existing.rows and existing.rows[0]["type"] in (
            "advancement", "advancement_+_tenure", "advancement_+_interim",
        ):
            return

    result = await client.query(ADVANCEMENT_PREFERENCE_SQL, [faculty_id])
    if not result.rows:
        raise HttpError(404, "Faculty not found")
    if result.rows[0].get("advancement_opt_in") is not True:
        raise HttpError(409, "The faculty member must opt in before an advancement review can start")
