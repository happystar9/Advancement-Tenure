from app.db import query, with_transaction
from app.lib.auth.roles import FET_ROLES
from app.lib.docs.review_access_window import grant_end, revoke_end, utcnow
from app.lib.dossiers.aa_review import aa_cleared_sql


def group_name(review_id):
    return f"faculty-review-{int(review_id)}"


async def ensure(review_id):
    result = await query(
        """INSERT INTO review_folder_grant (review_id, group_name)
           VALUES ($1, $2)
           ON CONFLICT (review_id) DO UPDATE
               SET updated_at = NOW()
           RETURNING *""",
        [review_id, group_name(review_id)],
    )

    return result.rows[0]


async def open_member_emails(review_id):
    result = await query(
        f"""SELECT LOWER(faculty.email) AS email
           FROM fac_review
           JOIN faculty ON faculty.id = fac_review.fac_id
           JOIN role ON role.id = fac_review.role_id
           JOIN review ON review.id = fac_review.review_id
           JOIN dossier ON dossier.id = review.dossier_id
           WHERE fac_review.review_id = $1
             AND role.name IN ('fet_lead', 'fet_member')
             AND fac_review.removed_at IS NULL
             AND fac_review.access_ends_at > NOW()
             AND {aa_cleared_sql("review", "dossier")}""",
        [review_id],
    )

    return sorted({row["email"] for row in result.rows if row.get("email")})


async def has_open_review_access(review_id, faculty_id):
    result = await query(
        f"""SELECT 1
           FROM fac_review
           JOIN role ON role.id = fac_review.role_id
           JOIN review ON review.id = fac_review.review_id
           JOIN dossier ON dossier.id = review.dossier_id
           WHERE fac_review.review_id = $1
             AND fac_review.fac_id = $2
             AND role.name IN ('fet_lead', 'fet_member')
             AND fac_review.removed_at IS NULL
             AND fac_review.access_ends_at > NOW()
             AND {aa_cleared_sql("review", "dossier")}""",
        [review_id, faculty_id],
    )

    return bool(result.rows)


async def find_grant(review_id):
    result = await query(
        "SELECT status, last_error, share_attempts FROM review_folder_grant WHERE review_id = $1",
        [review_id],
    )

    return result.rows[0] if result.rows else None


async def dossier_storage_folder(review_id):
    result = await query(
        """SELECT faculty.id AS faculty_id, faculty.first_name, faculty.last_name, faculty.email
           FROM review
           JOIN dossier ON dossier.id = review.dossier_id
           JOIN faculty ON faculty.id = dossier.faculty_id
           WHERE review.id = $1""",
        [review_id],
    )

    if not result.rows:
        return None

    return result.rows[0]


async def open_review_faculty_ids(faculty_id, role_name):
    return {row["faculty_id"] for row in await _open_reviews(faculty_id, role_name)}


async def open_review_ids(faculty_id, role_name):
    return {row["review_id"] for row in await _open_reviews(faculty_id, role_name)}


async def _open_reviews(faculty_id, role_name):
    if not faculty_id or role_name not in FET_ROLES:
        return []

    result = await query(
        f"""SELECT DISTINCT review.id AS review_id, dossier.faculty_id
           FROM fac_review
           JOIN role ON role.id = fac_review.role_id
           JOIN review ON review.id = fac_review.review_id
           JOIN dossier ON dossier.id = review.dossier_id
           WHERE fac_review.fac_id = $1
             AND role.name = $2
             AND fac_review.removed_at IS NULL
             AND fac_review.access_ends_at > NOW()
             AND {aa_cleared_sql("review", "dossier")}""",
        [faculty_id, role_name],
    )

    return result.rows


async def list_member_rows():
    result = await query(
        f"""SELECT
               review.id AS review_id,
               review.at_forward,
               review.at_changed_at,
               dossier.aa_status,
               {aa_cleared_sql("review", "dossier")} AS is_aa_cleared,
               review_type.type AS review_type,
               review.target_rank,
               candidate.rank AS candidate_rank,
               candidate.first_name AS candidate_first,
               candidate.last_name AS candidate_last,
               review_folder_grant.status,
               review_folder_grant.last_error,
               review_folder_grant.updated_at,
               member.first_name AS member_first,
               member.last_name AS member_last,
               member.email AS member_email,
               member.id AS member_id,
               role.name AS member_role,
               fac_review.access_ends_at
           FROM review
           JOIN review_type ON review_type.id = review.type_id
           JOIN dossier ON dossier.id = review.dossier_id
           JOIN faculty candidate ON candidate.id = dossier.faculty_id
           JOIN fac_review ON fac_review.review_id = review.id
           JOIN role ON role.id = fac_review.role_id
           JOIN faculty member ON member.id = fac_review.fac_id
           LEFT JOIN review_folder_grant ON review_folder_grant.review_id = review.id
           WHERE role.name IN ('fet_lead', 'fet_member')
             AND fac_review.removed_at IS NULL
           ORDER BY candidate.last_name, candidate.first_name, review.id,
                    role.name, member.last_name, member.first_name""",
    )

    return result.rows


async def due_reviews(attempt_cap, retry_after_minutes):
    first_wait, later_wait = retry_after_minutes
    result = await query(
        """SELECT review_id, should_revoke OR should_resync IS TRUE AS should_reset FROM (
               SELECT grant_row.*, (
                   EXISTS (
                       SELECT 1 FROM fac_review
                       JOIN role ON role.id = fac_review.role_id
                       WHERE fac_review.review_id = grant_row.review_id
                         AND role.name IN ('fet_lead', 'fet_member')
                         AND fac_review.access_ends_at <= NOW()
                         AND fac_review.access_ends_at > grant_row.updated_at
                   )
                   OR (
                       grant_row.status = 'active'
                       AND NOT EXISTS (
                           SELECT 1 FROM fac_review
                           JOIN role ON role.id = fac_review.role_id
                           WHERE fac_review.review_id = grant_row.review_id
                             AND role.name IN ('fet_lead', 'fet_member')
                             AND fac_review.removed_at IS NULL
                             AND fac_review.access_ends_at > NOW()
                       )
                   )
               ) AS should_revoke
               FROM review_folder_grant grant_row
           ) AS grant_state
           WHERE (sync_claimed_until IS NULL OR sync_claimed_until < NOW())
             AND (
                 should_revoke
                 OR should_resync IS TRUE
                 OR (status IN ('pending', 'failed', 'revoking') AND share_attempts = 0)
                 OR (status IN ('pending', 'failed', 'revoking')
                     AND share_attempts BETWEEN 1 AND $1::int - 1
                     AND updated_at <= NOW() - make_interval(mins => CASE share_attempts
                         WHEN 1 THEN $2::int ELSE $3::int END))
             )
           ORDER BY updated_at
           LIMIT 20""",
        [attempt_cap, first_wait, later_wait],
    )

    return [(row["review_id"], bool(row["should_reset"])) for row in result.rows]


# Longer than a full share sync can take; a claim left by a stopped backend expires after this.
CLAIM_MINUTES = 15

CLAIM_SQL = """UPDATE review_folder_grant
   SET sync_claimed_until = NOW() + make_interval(mins => $2::int), should_resync = FALSE
   WHERE review_id = $1
     AND (sync_claimed_until IS NULL OR sync_claimed_until < NOW())
   RETURNING *"""

REQUEST_RESYNC_SQL = "UPDATE review_folder_grant SET should_resync = TRUE WHERE review_id = $1"

FINISH_SQL = """UPDATE review_folder_grant
   SET group_id = $2, folder_path = $3, status = $4, last_error = $5,
       share_attempts = $6, sync_claimed_until = NULL, updated_at = NOW()
   WHERE review_id = $1"""

RELEASE_SQL = "UPDATE review_folder_grant SET sync_claimed_until = NULL WHERE review_id = $1"


# Runs callback on the claimed row with no transaction open, so slow SharePoint calls never
# hold a row lock or a pooled connection. If another sync holds the row, this one is queued
# for the access worker and None is returned.
async def claimed(review_id, callback):
    result = await query(CLAIM_SQL, [review_id, CLAIM_MINUTES])

    if not result.rows:
        await query(REQUEST_RESYNC_SQL, [review_id])
        return None

    row = result.rows[0]

    try:
        await callback(row)
    except BaseException:
        await query(RELEASE_SQL, [review_id])
        raise

    await query(FINISH_SQL, [
        review_id,
        row["group_id"],
        row["folder_path"],
        row["status"],
        row["last_error"],
        int(row.get("share_attempts") or 0),
    ])

    return row


async def _set_team_windows(review_id, member_ids, next_end, outcome):
    selected = set(member_ids)

    async def work(client):
        result = await client.query(
            """SELECT fac_review.id, fac_review.fac_id, fac_review.access_ends_at
               FROM fac_review
               JOIN role ON role.id = fac_review.role_id
               WHERE fac_review.review_id = $1
                 AND role.name IN ('fet_lead', 'fet_member')
                 AND fac_review.removed_at IS NULL
               FOR UPDATE""",
            [review_id],
        )
        team_ids = {row["fac_id"] for row in result.rows}

        if not team_ids:
            return "missing"

        if not selected or not selected <= team_ids:
            return "invalid"

        for row in result.rows:
            ends_at = next_end(row["access_ends_at"], row["fac_id"] in selected)

            if ends_at == row["access_ends_at"]:
                continue

            await client.query(
                "UPDATE fac_review SET access_ends_at = $1 WHERE id = $2",
                [ends_at, row["id"]],
            )

        return outcome

    return await with_transaction(work)


async def grant_open_windows(review_id, member_ids, months):
    now = utcnow()

    def next_end(current_end, is_selected):
        return grant_end(current_end, is_selected, months, now)

    return await _set_team_windows(review_id, member_ids, next_end, "granted")


async def close_open_team_windows(review_id):
    result = await query(
        """UPDATE fac_review
           SET access_ends_at = NOW() - INTERVAL '1 second'
           FROM role, faculty
           WHERE role.id = fac_review.role_id
             AND faculty.id = fac_review.fac_id
             AND fac_review.review_id = $1
             AND role.name IN ('fet_lead', 'fet_member')
             AND fac_review.access_ends_at > NOW()
           RETURNING fac_review.fac_id, faculty.first_name, faculty.last_name""",
        [review_id],
    )

    return result.rows


async def close_windows(review_id, member_ids):
    now = utcnow()

    def next_end(current_end, is_selected):
        return revoke_end(current_end, now) if is_selected else current_end

    return await _set_team_windows(review_id, member_ids, next_end, "revoked")
