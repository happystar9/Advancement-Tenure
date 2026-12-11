from app.db import query
from app.lib.dossiers.academic_year import academic_year_label
from app.lib.dossiers.past_review_decision import past_review_decision
from app.lib.fet_forms.recommendation_letter import DISSENT_CATEGORY
from app.lib.fet_forms.recommendation_letter import LETTER_EXISTS_SQL
from app.repositories.dossiers.dossier_lookup import (
    ensure_current_dossier,
    submitted_at_value,
)


DISSENT_EXISTS_SQL = f"""
  EXISTS (
    SELECT 1
    FROM doc_review dr
    JOIN doc dissent_doc ON dissent_doc.id = dr.doc_id
    JOIN dossier_category dissent_cat ON dissent_cat.id = dissent_doc.category_id
    WHERE dr.review_id = rv.id
      AND dissent_cat.label = '{DISSENT_CATEGORY}'
  )
"""

PAST_LIST_SQL = f"""
SELECT
    d.id AS dossier_id,
    d.created_date,
    d.submitted_at,
    rv.id AS review_id,
    review_type.type AS review_type,
    rv.target_rank,
    rv.fet_forward,
    rv.at_forward,
    rv.provost_forward,
    rv.pres_approve,
    rv.bot_approve,
    rv.ended_early_at,
    {LETTER_EXISTS_SQL} AS has_letter,
    {DISSENT_EXISTS_SQL} AS has_dissent
FROM dossier d
JOIN review rv ON rv.dossier_id = d.id
JOIN review_type ON review_type.id = rv.type_id
WHERE d.faculty_id = $1
  AND (d.submitted_at IS NOT NULL OR rv.ended_early_at IS NOT NULL)
  AND d.id <> $2
  AND review_type.type <> 'annual'
ORDER BY d.created_date DESC, d.id DESC, rv.date_started DESC, rv.id DESC
"""

PAST_ONE_SQL = f"""
SELECT
    d.id AS dossier_id,
    d.faculty_id,
    d.created_date,
    d.submitted_at,
    rv.id AS review_id,
    review_type.type AS review_type,
    rv.target_rank,
    rv.fet_forward,
    rv.at_forward,
    rv.provost_forward,
    rv.pres_approve,
    rv.bot_approve,
    rv.ended_early_at,
    {LETTER_EXISTS_SQL} AS has_letter,
    {DISSENT_EXISTS_SQL} AS has_dissent
FROM dossier d
JOIN review rv ON rv.dossier_id = d.id
JOIN review_type ON review_type.id = rv.type_id
WHERE d.faculty_id = $1
  AND d.id = $2
  AND (d.submitted_at IS NOT NULL OR rv.ended_early_at IS NOT NULL)
  AND d.id <> $3
  AND review_type.type <> 'annual'
ORDER BY rv.date_started DESC, rv.id DESC
LIMIT 1
"""


def outcome_fields(row):
    return {
        "fetForward": bool(row.get("fet_forward")),
        "atForward": bool(row.get("at_forward")),
        "provostForward": bool(row.get("provost_forward")),
        "presApprove": bool(row.get("pres_approve")),
        "botApprove": bool(row.get("bot_approve")),
        "endedEarly": bool(row.get("ended_early_at")),
    }


def to_past_dossier_summary(row):
    return {
        "dossierId": row["dossier_id"],
        "submittedAt": submitted_at_value(row.get("submitted_at")),
        "academicYear": academic_year_label(row.get("created_date")),
        "reviewType": row.get("review_type"),
        "targetRank": row.get("target_rank"),
        "reviewId": row.get("review_id"),
        "hasLetter": bool(row.get("has_letter")),
        "hasDissent": bool(row.get("has_dissent")),
        "outcomes": outcome_fields(row),
        "finalDecision": past_review_decision(row.get("review_type"), outcome_fields(row)),
    }


async def current_dossier_id(faculty_id):
    dossier = await ensure_current_dossier(faculty_id)

    if not dossier:
        return None

    return dossier["id"]


async def find_past_dossiers(faculty_id):
    current_id = await current_dossier_id(faculty_id)

    if not current_id:
        return []

    result = await query(PAST_LIST_SQL, [faculty_id, current_id])
    seen = set()
    past = []

    for row in result.rows:
        dossier_id = row["dossier_id"]

        if dossier_id in seen:
            continue

        seen.add(dossier_id)
        past.append(to_past_dossier_summary(row))

    return past


async def find_past_dossier(faculty_id, dossier_id):
    current_id = await current_dossier_id(faculty_id)

    if not current_id or dossier_id == current_id:
        return None

    result = await query(PAST_ONE_SQL, [faculty_id, dossier_id, current_id])

    if not result.rows:
        return None

    return to_past_dossier_summary(result.rows[0])
