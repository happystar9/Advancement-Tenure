from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.dossiers.aa_review import aa_cleared_sql
from app.lib.dossiers.dossier_finished import is_review_open
from app.lib.fet_forms.recommendation_letter import (
    LETTER_ALL_AGREED_SQL as LETTER_ALL_AGREED_SQL,
)
from app.lib.fet_forms.recommendation_letter import (
    LETTER_AUTHOR_SQL as LETTER_AUTHOR_SQL,
)
from app.lib.fet_forms.recommendation_letter import (
    LETTER_EXISTS_SQL as LETTER_EXISTS_SQL,
)
from app.lib.fet_forms.recommendation_letter import (
    LETTER_SENT_SQL as LETTER_SENT_SQL,
)
from app.lib.people.review_type_label import resolved_target_rank
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.dossiers.dossier_contents import filled_labels_sql
from app.repositories.fet_teams.fet_review_map import to_fet_team, to_roster_member
from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql
from app.repositories.fet_teams.fet_review_sql import (
    CHAIR_JOIN_SQL,
    HAS_FET_SQL,
    HAS_RESPONSE_SQL,
    OBSERVATION_COUNT_SQL,
    ON_TEAM_SQL,
)


async def find_fet_teams(division, member_id=None):
    reviews = await find_fet_reviews(division, member_id)
    semesters = await load_academic_semesters() if reviews else []
    roster_rows = await find_fet_roster([row["id"] for row in reviews])
    roster_by_review = {}

    for row in roster_rows:
        members = roster_by_review.get(row["review_id"])

        if members is None:
            members = []

        members.append(to_roster_member(row))
        roster_by_review[row["review_id"]] = members

    return [
        to_fet_team(review, roster_by_review.get(review["id"]) or [], semesters)
        for review in reviews
    ]


async def find_fet_team_by_review_id(review_id, division):
    teams = await find_fet_teams(division)

    return next(
        (team for team in teams if team["reviewId"] == review_id),
        None,
    )


async def find_role_id(client, name):
    result = await client.query("SELECT id FROM role WHERE name = $1", [name])

    if not result.rows:
        return None

    return result.rows[0].get("id")


async def find_review_type_id(client, type):
    result = await client.query("SELECT id FROM review_type WHERE type = $1", [type])

    if not result.rows:
        return None

    return result.rows[0].get("id")


async def find_fet_reviews(division=None, member_id=None):
    result = await query(
        f"""SELECT
        rv.id,
        rv.date_due,
        rv.letter_due_extended_to,
        rv.response_due_extended_to,
        rv.packet_due_extended_to,
        rv.date_started,
        rv.lor_sent_at,
        rv.created_at,
        rv.updated_at,
        rt.type AS review_type,
        rv.target_rank,
        f.id AS faculty_id,
        f.first_name,
        f.last_name,
        f.department,
        f.division,
        f.rank,
        f.first_hire_date AS employment_start_date,
        {tenure_reduction_sql()},
        f.badger_id,
        chair.name AS chair_name,
        rv.at_forward,
        rv.at_changed_at,
        rv.at_recommend,
        rv.provost_forward,
        rv.provost_changed_at,
        rv.pres_approve,
        rv.pres_changed_at,
        rv.bot_approve,
        rv.bot_changed_at,
        rv.fet_forward,
        rv.fet_forward_changed_at,
        rv.ended_early_at,
        rv.ended_early_reason,
        {OBSERVATION_COUNT_SQL} AS observation_count,
        {LETTER_EXISTS_SQL} AS has_letter,
        {LETTER_AUTHOR_SQL} AS letter_author,
        {LETTER_ALL_AGREED_SQL} AS has_all_agreed,
        {LETTER_SENT_SQL} AS has_letter_sent,
        {HAS_RESPONSE_SQL} AS has_response,
        {aa_cleared_sql("rv", "d")} AS is_aa_cleared,
        d.aa_status,
        d.due_extended_to,
        {filled_labels_sql("d")} AS filled_dossier_labels
     FROM review rv
     JOIN review_type rt ON rt.id = rv.type_id
     JOIN dossier d ON d.id = rv.dossier_id
     JOIN faculty f ON f.id = d.faculty_id
     {CHAIR_JOIN_SQL}
     WHERE {HAS_FET_SQL}
       AND ($1::text IS NULL OR f.division = $1)
       AND {ON_TEAM_SQL}
     ORDER BY rv.date_due ASC, f.last_name, f.first_name""",
        [division, member_id],
    )

    return result.rows


async def find_fet_roster(review_ids):
    if len(review_ids) == 0:
        return []

    result = await query(
        """SELECT
        fr.review_id,
        f.id,
        f.first_name,
        f.last_name,
        f.department,
        f.division,
        f.tenure_status,
        f.rank,
        r.name AS role_name,
        fr.dossier_reviewed_at,
        fr.comprehensive_prepared_at
     FROM fac_review fr
     JOIN faculty f ON f.id = fr.fac_id
     JOIN role r ON r.id = fr.role_id
     WHERE fr.review_id = ANY($1::int[])
       AND r.name IN ('fet_lead', 'fet_member')
       AND fr.removed_at IS NULL
     ORDER BY r.name ASC, f.last_name, f.first_name""",
        [review_ids],
    )

    return result.rows


class OpenFetReview(BaseModel):
    id: Any
    dossierId: Any
    reviewType: Any
    targetRank: Any = None
    facultyId: Any
    hasFet: Any
    isForwarded: bool = False


# Pass the transaction client when called inside a transaction, so the read sees its writes.
# The latest FET review counts only while it is open, unless include_closed asks for it anyway.
async def find_open_fet_review(faculty_id, client=None, include_closed=False):
    run_query = client.query if client else query
    result = await run_query(
        f"""SELECT
        rv.id,
        rv.dossier_id,
        rt.type AS review_type,
        rv.target_rank,
        f.rank,
        d.faculty_id,
        rv.ended_early_at,
        rv.fet_forward,
        rv.provost_forward,
        rv.at_forward,
        rv.at_changed_at,
        rv.pres_approve,
        rv.pres_changed_at,
        rv.bot_approve,
        rv.bot_changed_at,
        {HAS_FET_SQL} AS has_fet
     FROM dossier d
     JOIN review rv ON rv.dossier_id = d.id
     JOIN review_type rt ON rt.id = rv.type_id
     JOIN faculty f ON f.id = d.faculty_id
     WHERE d.faculty_id = $1
       AND rt.type IN (
         'advancement',
         'tenure',
         'advancement_+_tenure',
         'interim',
         'advancement_+_interim'
       )
     ORDER BY rv.date_started DESC, rv.id DESC
     LIMIT 1""",
        [faculty_id],
    )

    row = result.rows[0] if result.rows else None

    if not row:
        return None

    if not include_closed and not is_review_open(row, await load_academic_semesters(client)):
        return None

    return OpenFetReview(
        id=row["id"],
        dossierId=row["dossier_id"],
        reviewType=row["review_type"],
        targetRank=resolved_target_rank(
            row["review_type"],
            row.get("target_rank"),
            row.get("rank"),
        ),
        facultyId=row["faculty_id"],
        hasFet=row["has_fet"],
        isForwarded=bool(row.get("fet_forward") or row.get("at_forward") or row.get("provost_forward")),
    ).model_dump()
