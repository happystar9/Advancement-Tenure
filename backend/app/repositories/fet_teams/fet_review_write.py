import logging

from app.db import with_transaction
from app.errors import HttpError
from app.lib.docs.review_access import sync_review_access
from app.lib.docs.review_access_window import access_end_for_member, utcnow
from app.lib.fet_teams.removed_member_drafts import delete_removed_member_drafts
from app.lib.fet_teams.team_review_choice import require_team_can_join
from app.lib.people.review_type_label import snapshot_target_rank
from app.repositories.dossiers.dossier_lookup import ensure_dossier_id
from app.repositories.fet_teams.fet_review_repository import (
    find_open_fet_review,
    find_review_type_id,
    find_role_id,
)
from app.repositories.people.advancement_preference_repository import (
    require_advancement_opt_in,
)

logger = logging.getLogger("app")


async def save_fet_team(
    review_id,
    faculty_id,
    review_type,
    due_date,
    lead_id,
    member_ids,
    faculty_actor_id,
    staff_actor_id,
    is_create,
    is_type_change=False,
):
    async def run(client):
        faculty = await client.query("SELECT id, rank FROM faculty WHERE id = $1 FOR UPDATE", [faculty_id])
        faculty_rank = faculty.rows[0]["rank"] if faculty.rows else None
        target_rank = snapshot_target_rank(review_type, faculty_rank)

        # An admin switching an existing review to advancement needs the same opt-in as a new one.
        is_type_checked = is_create or is_type_change

        if is_type_checked and review_type in ("advancement", "advancement_+_tenure", "advancement_+_interim"):
            await require_advancement_opt_in(client, faculty_id, review_id)

        next_review_id = (
            review_id
            if review_id
            else await ensure_candidate_review(
                client,
                faculty_id,
                review_type,
                due_date,
                faculty_actor_id,
                staff_actor_id,
                target_rank=target_rank,
            )
        )

        lead_role_id = await find_role_id(client, "fet_lead")
        member_role_id = await find_role_id(client, "fet_member")

        if is_create:
            open_review = await find_open_fet_review(faculty_id, client)

            if open_review and open_review["id"] == next_review_id:
                require_team_can_join(open_review)

        removed_ids.extend(await replace_fet_members(
            client,
            next_review_id,
            lead_id,
            member_ids,
            lead_role_id,
            member_role_id,
        ))

        review_type_id = await find_review_type_id(client, review_type)

        if review_type_id is None:
            raise HttpError(400, f"Unknown review type: {review_type}")

        await client.query(
            """UPDATE review
                SET type_id = $1,
                    date_due = $2,
                    target_rank = CASE
                        WHEN $6::varchar IS NULL THEN NULL
                        ELSE COALESCE(target_rank, $6)
                    END,
                    updated_at = NOW(),
                    updated_by_faculty_id = $3,
                    updated_by_staff_id = $4
                WHERE id = $5""",
            [
                review_type_id,
                due_date,
                faculty_actor_id,
                staff_actor_id,
                next_review_id,
                target_rank,
            ],
        )

        return next_review_id

    removed_ids = []
    saved_id = await with_transaction(run)

    # A failed SharePoint sync must not stop the team save; it is retried later.
    try:
        await sync_review_access(saved_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s dossier access will be retried.", saved_id)

    await delete_removed_member_drafts(saved_id, removed_ids)

    return saved_id


# A member taken off the team keeps their row, marked removed with access closed, so the work linked
# to it stays. Putting them back clears the mark and opens a fresh access window.
async def replace_fet_members(
    client, review_id, lead_id, member_ids, lead_role_id, member_role_id
):
    existing = await client.query(
        """SELECT
        fr.id,
        fr.fac_id,
        fr.access_ends_at,
        fr.removed_at,
        r.name AS role_name
     FROM fac_review fr
     JOIN role r ON r.id = fr.role_id
     WHERE fr.review_id = $1
       AND r.name IN ('fet_lead', 'fet_member')""",
        [review_id],
    )

    desired = set(member_ids)
    existing_by_fac = {row["fac_id"]: row for row in existing.rows}
    removed_ids = []

    for row in existing.rows:
        if row["fac_id"] in desired or row.get("removed_at"):
            continue

        await client.query(
            """UPDATE fac_review
               SET removed_at = NOW(),
                   access_ends_at = NOW() - INTERVAL '1 second'
               WHERE id = $1""",
            [row["id"]],
        )
        removed_ids.append(row["fac_id"])

    now = utcnow()

    for faculty_id in member_ids:
        role_id = lead_role_id if faculty_id == lead_id else member_role_id
        current = existing_by_fac.get(faculty_id)

        if not current:
            await client.query(
                """INSERT INTO fac_review (fac_id, role_id, review_id, access_ends_at)
                   VALUES ($1, $2, $3, $4)""",
                [faculty_id, role_id, review_id, access_end_for_member(None, now)],
            )
            continue

        if current.get("removed_at"):
            await client.query(
                "UPDATE fac_review SET removed_at = NULL, role_id = $1, access_ends_at = $2 WHERE id = $3",
                [role_id, access_end_for_member(None, now), current["id"]],
            )
            continue

        is_lead = current["role_name"] == "fet_lead"

        if is_lead != (faculty_id == lead_id) or current.get("access_ends_at") is None:
            await client.query(
                "UPDATE fac_review SET role_id = $1, access_ends_at = $2 WHERE id = $3",
                [role_id, access_end_for_member(current.get("access_ends_at"), now), current["id"]],
            )

    return removed_ids


async def delete_fet_team(review_id):
    async def run(client):
        started = await client.query(
            """SELECT
        EXISTS (
          SELECT 1
          FROM course_observation co
          JOIN fac_review fr ON fr.id = co.fac_review_id
          WHERE fr.review_id = $1
        ) AS has_observation,
        EXISTS (
          SELECT 1 FROM comprehensive_review cr WHERE cr.review_id = $1
        ) AS has_comprehensive_review""",
            [review_id],
        )
        work = started.rows[0] if started.rows else {}

        if work.get("has_observation") or work.get("has_comprehensive_review"):
            raise HttpError(
                409, "This team has already started its review work and cannot be deleted"
            )

        await client.query(
            """DELETE FROM fac_review fr
     USING role r
     WHERE r.id = fr.role_id
       AND fr.review_id = $1
       AND r.name IN ('fet_lead', 'fet_member')""",
            [review_id],
        )

    await with_transaction(run)

    # A failed SharePoint sync must not stop the team delete; it is retried later.
    try:
        await sync_review_access(review_id, should_reset_attempts=True)
    except Exception:
        logger.exception("Review %s dossier access will be retried.", review_id)


async def ensure_candidate_review(
    client,
    faculty_id,
    review_type,
    due_date,
    faculty_actor_id,
    staff_actor_id,
    target_rank=None,
):
    open_review = await find_open_fet_review(faculty_id, client)

    if open_review and open_review.get("hasFet"):
        raise HttpError(409, "That faculty member already has a Faculty Evaluation Team")

    if open_review:
        return open_review["id"]

    dossier_id = await ensure_dossier_id(client, faculty_id)
    type_id = await find_review_type_id(client, review_type)
    faculty_role_id = await find_role_id(client, "faculty_member")
    inserted = await client.query(
        """INSERT INTO review (
        type_id, dossier_id, pres_approve, provost_forward, bot_approve, at_forward,
        date_started, date_due, target_rank, created_by_faculty_id, created_by_staff_id,
        updated_by_faculty_id, updated_by_staff_id
     ) VALUES ($1, $2, FALSE, FALSE, FALSE, FALSE, CURRENT_DATE, $3, $4, $5, $6, $5, $6)
     RETURNING id""",
        [type_id, dossier_id, due_date, target_rank, faculty_actor_id, staff_actor_id],
    )

    review_id = inserted.rows[0]["id"]

    await client.query(
        "INSERT INTO fac_review (fac_id, role_id, review_id) VALUES ($1, $2, $3)",
        [faculty_id, faculty_role_id, review_id],
    )

    return review_id
