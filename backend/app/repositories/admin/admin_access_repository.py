from psycopg.errors import UniqueViolation

from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.admin.admin_access import (
    NEW_STAFF,
    ROLE_LABELS,
    STAFF_EMAIL_LIMIT,
    admin_email_error,
    revoke_error,
)
from app.lib.people.names import full_name

ADMIN_ROLE_SQL = "(SELECT id FROM role WHERE name = 'admin')"

ACTIVE_ADMIN_EMAILS_SQL = f"""
SELECT LOWER(s.email)
FROM staff s
JOIN staff_role sr ON sr.staff_id = s.id
WHERE sr.role_id = {ADMIN_ROLE_SQL}
  AND sr.revoked_at IS NULL
"""

ACTIVE_ADMIN_EMAIL_ROWS_SQL = f"""
SELECT DISTINCT LOWER(s.email) AS email
FROM staff s
JOIN staff_role sr ON sr.staff_id = s.id
WHERE sr.role_id = {ADMIN_ROLE_SQL}
  AND sr.revoked_at IS NULL
"""

# People who were admins and are not now, so their SharePoint edit access can be taken back.
FORMER_ADMIN_EMAIL_ROWS_SQL = f"""
SELECT DISTINCT LOWER(s.email) AS email
FROM staff s
JOIN staff_role sr ON sr.staff_id = s.id
WHERE sr.role_id = {ADMIN_ROLE_SQL}
  AND sr.revoked_at IS NOT NULL
  AND LOWER(s.email) NOT IN ({ACTIVE_ADMIN_EMAILS_SQL})
"""

# Faculty (the Banner-synced table) with what Banner last sent for their offices, plus staff who are not faculty.
CANDIDATES_SQL = """
SELECT 'faculty' AS kind, f.id, f.first_name, f.last_name, f.email, f.department AS detail,
       f.division, chair.last_banner_value AS banner_chair, dean.last_banner_value AS banner_dean
FROM faculty f
LEFT JOIN faculty_field_sync chair ON chair.faculty_id = f.id AND chair.field = 'department_chair'
LEFT JOIN faculty_field_sync dean ON dean.faculty_id = f.id AND dean.field = 'division_dean'
UNION ALL
SELECT 'staff' AS kind, s.id, s.first_name, s.last_name, s.email, NULL AS detail,
       NULL AS division, NULL AS banner_chair, NULL AS banner_dean
FROM staff s
WHERE NOT EXISTS (SELECT 1 FROM faculty f WHERE LOWER(f.email) = LOWER(s.email))
ORDER BY last_name, first_name
"""

FACULTY_SQL = """
SELECT first_name, last_name, email FROM faculty WHERE id = $1
"""

STAFF_BY_EMAIL_SQL = "SELECT id FROM staff WHERE LOWER(email) = LOWER($1)"

FACULTY_BY_EMAIL_SQL = "SELECT id FROM faculty WHERE LOWER(email) = LOWER($1)"

# staff.role_id is NOT NULL until a later release drops it; new rows carry the granted role there too.
INSERT_STAFF_SQL = """
INSERT INTO staff (first_name, last_name, email, role_id)
VALUES ($1, $2, $3, (SELECT id FROM role WHERE name = $4))
RETURNING id
"""

GRANT_SQL = """
INSERT INTO staff_role (staff_id, role_id, granted_at, granted_by_staff_id)
VALUES ($1, (SELECT id FROM role WHERE name = $3), NOW(), $2)
ON CONFLICT (staff_id, role_id) WHERE revoked_at IS NULL DO NOTHING
RETURNING id
"""

LOCK_ACTIVE_HOLDERS_SQL = """
SELECT staff_id
FROM staff_role
WHERE role_id = (SELECT id FROM role WHERE name = $1)
  AND revoked_at IS NULL
FOR UPDATE
"""

REVOKE_SQL = """
UPDATE staff_role
SET revoked_at = NOW(), revoked_by_staff_id = $2
WHERE staff_id = $1
  AND role_id = (SELECT id FROM role WHERE name = $3)
  AND revoked_at IS NULL
"""

STAFF_NAME_SQL = "SELECT first_name, last_name FROM staff WHERE id = $1"

STAFF_EMAIL_SQL = "SELECT email FROM staff WHERE id = $1"


async def find_access_candidates():
    result = await query(CANDIDATES_SQL)

    return result.rows


async def _staff_id_for_faculty(client, faculty_id, role_name):
    faculty = (await client.query(FACULTY_SQL, [faculty_id])).rows

    if not faculty:
        raise HttpError(404, "That faculty member was not found")

    person = faculty[0]
    existing = (await client.query(STAFF_BY_EMAIL_SQL, [person["email"]])).rows

    if existing:
        return existing[0]["id"]

    if len(person["email"]) > STAFF_EMAIL_LIMIT:
        raise HttpError(400, "That faculty member's email is too long for a staff account")

    created = await client.query(
        INSERT_STAFF_SQL,
        [person["first_name"], person["last_name"], person["email"], role_name],
    )

    return created.rows[0]["id"]


async def _create_new_staff(client, new_staff, role_name):
    """Adds someone who is in neither faculty nor staff, refusing an email either table already has."""
    email = new_staff["email"]

    if (await client.query(FACULTY_BY_EMAIL_SQL, [email])).rows:
        raise HttpError(409, "That email belongs to a faculty member. Pick them from the list instead.")

    if (await client.query(STAFF_BY_EMAIL_SQL, [email])).rows:
        raise HttpError(409, "That email belongs to a staff member. Pick them from the list instead.")

    try:
        created = await client.query(
            INSERT_STAFF_SQL,
            [new_staff["firstName"], new_staff["lastName"], email, role_name],
        )
    except UniqueViolation as error:
        raise HttpError(409, "That email belongs to a staff member. Pick them from the list instead.") from error

    return created.rows[0]["id"]


async def _require_staff(client, staff_id):
    if not (await client.query(STAFF_NAME_SQL, [staff_id])).rows:
        raise HttpError(404, "That staff member was not found")

    return staff_id


async def grant_staff_role(kind, person_id, role_name, granted_by, new_staff=None):
    """kind 'new' creates the staff account from new_staff first. Returns the staff id."""
    async def grant(client):
        if kind == NEW_STAFF:
            staff_id = await _create_new_staff(client, new_staff, role_name)
        elif kind == "faculty":
            staff_id = await _staff_id_for_faculty(client, person_id, role_name)
        else:
            staff_id = await _require_staff(client, person_id)

        email = (await client.query(STAFF_EMAIL_SQL, [staff_id])).rows[0]["email"]
        email_error = admin_email_error(role_name, email)

        if email_error:
            raise HttpError(400, email_error)

        inserted = await client.query(GRANT_SQL, [staff_id, granted_by, role_name])

        if not inserted.rows:
            raise HttpError(409, f"That person already has {ROLE_LABELS[role_name]} access")

        return staff_id

    return await with_transaction(grant)


async def revoke_staff_role(staff_id, role_name, revoked_by):
    async def revoke(client):
        rows = (await client.query(LOCK_ACTIVE_HOLDERS_SQL, [role_name])).rows
        active_ids = [row["staff_id"] for row in rows]
        error = revoke_error(role_name, staff_id, revoked_by, active_ids)

        if error:
            raise HttpError(error[0], error[1])

        await client.query(REVOKE_SQL, [staff_id, revoked_by, role_name])

    await with_transaction(revoke)


async def find_staff_name(staff_id):
    rows = (await query(STAFF_NAME_SQL, [staff_id])).rows

    if not rows:
        return None

    return full_name(rows[0]["first_name"], rows[0]["last_name"])


async def find_active_admin_emails():
    rows = (await query(ACTIVE_ADMIN_EMAIL_ROWS_SQL)).rows

    return [row["email"] for row in rows if row["email"]]


async def find_former_admin_emails():
    rows = (await query(FORMER_ADMIN_EMAIL_ROWS_SQL)).rows

    return [row["email"] for row in rows if row["email"]]


SCOPE_FILTER = """
WHERE $1 = 'all'
   OR ($1 = 'current' AND revoked_at IS NULL)
   OR ($1 = 'revoked' AND revoked_at IS NOT NULL)
"""

# One row per person and staff role: their current grant, or else their latest one.
STAFF_LIST_SQL = f"""
SELECT * FROM (
    SELECT 'staff' AS source, a.id AS grant_id, r.name AS role_name, NULL AS place,
           a.staff_id, f.id AS faculty_id, s.first_name, s.last_name, s.email,
           f.department, f.badger_id, a.granted_at, a.revoked_at,
           CONCAT_WS(' ', granter.first_name, granter.last_name) AS granted_by,
           CONCAT_WS(' ', revoker.first_name, revoker.last_name) AS revoked_by,
           COALESCE(roles.names, ARRAY[]::text[]) AS staff_role_names
    FROM (
        SELECT DISTINCT ON (sr.staff_id, sr.role_id) sr.*
        FROM staff_role sr
        JOIN role r ON r.id = sr.role_id
        WHERE r.name = ANY($2::text[])
        ORDER BY sr.staff_id, sr.role_id, sr.revoked_at IS NULL DESC, sr.revoked_at DESC, sr.id DESC
    ) a
    JOIN role r ON r.id = a.role_id
    JOIN staff s ON s.id = a.staff_id
    LEFT JOIN staff granter ON granter.id = a.granted_by_staff_id
    LEFT JOIN staff revoker ON revoker.id = a.revoked_by_staff_id
    LEFT JOIN faculty f ON LOWER(f.email) = LOWER(s.email)
    LEFT JOIN LATERAL (
        SELECT ARRAY_AGG(other_role.name::text) AS names
        FROM staff_role other
        JOIN role other_role ON other_role.id = other.role_id
        WHERE other.staff_id = s.id
          AND other.revoked_at IS NULL
    ) roles ON TRUE
) rows
{SCOPE_FILTER}
"""

# One row per person, office and department or division: the open term, or else the latest one.
# banner_value is what Banner last sent for that office; NULL means no pull has covered them yet.
OFFICE_LIST_SQL = f"""
SELECT * FROM (
    SELECT 'office' AS source, o.id AS grant_id, o.office AS role_name,
           CASE WHEN o.office = 'department_chair' THEN o.department ELSE o.division END AS place,
           s.id AS staff_id, f.id AS faculty_id, f.first_name, f.last_name, f.email,
           f.department, f.badger_id, o.started_on AS granted_at, o.ended_on AS revoked_at,
           '' AS granted_by, '' AS revoked_by,
           COALESCE(roles.names, ARRAY[]::text[]) AS staff_role_names,
           sync.last_banner_value AS banner_value,
           (
               SELECT STRING_AGG(
                   CASE WHEN cur.office = 'department_chair' THEN cur.department ELSE cur.division END,
                   '; ' ORDER BY cur.department, cur.division
               )
               FROM faculty_office cur
               WHERE cur.faculty_id = f.id AND cur.office = o.office AND cur.ended_on IS NULL
           ) AS our_value,
           EXISTS (
               SELECT 1 FROM banner_conflict c
               WHERE c.status = 'open' AND c.kind = 'office'
                 AND c.faculty_id = f.id AND c.field = o.office
           ) AS has_open_conflict
    FROM (
        SELECT DISTINCT ON (fo.faculty_id, fo.office, COALESCE(fo.department, ''), fo.division) fo.*
        FROM faculty_office fo
        ORDER BY fo.faculty_id, fo.office, COALESCE(fo.department, ''), fo.division,
                 fo.ended_on IS NULL DESC, fo.ended_on DESC, fo.id DESC
    ) o
    JOIN faculty f ON f.id = o.faculty_id
    LEFT JOIN staff s ON LOWER(s.email) = LOWER(f.email)
    LEFT JOIN faculty_field_sync sync ON sync.faculty_id = f.id AND sync.field = o.office
    LEFT JOIN LATERAL (
        SELECT ARRAY_AGG(r.name::text) AS names
        FROM staff_role sr
        JOIN role r ON r.id = sr.role_id
        WHERE sr.staff_id = s.id
          AND sr.revoked_at IS NULL
    ) roles ON TRUE
) rows
{SCOPE_FILTER}
"""

PLACES_SQL = """
SELECT 'department' AS kind, department AS name FROM faculty WHERE department IS NOT NULL AND department <> ''
UNION
SELECT 'division' AS kind, division AS name FROM faculty WHERE division IS NOT NULL AND division <> ''
UNION
SELECT 'department' AS kind, department AS name FROM faculty_office WHERE department IS NOT NULL
UNION
SELECT 'division' AS kind, division AS name FROM faculty_office WHERE division IS NOT NULL
ORDER BY kind, name
"""


def _sort_key(row):
    return ((row["last_name"] or "").lower(), (row["first_name"] or "").lower(), row["role_name"])


async def find_access_rows(scope, staff_roles):
    staff = (await query(STAFF_LIST_SQL, [scope, list(staff_roles)])).rows
    offices = (await query(OFFICE_LIST_SQL, [scope])).rows

    return sorted([*staff, *offices], key=_sort_key)


async def find_access_places():
    rows = (await query(PLACES_SQL)).rows

    return {
        "departments": [row["name"] for row in rows if row["kind"] == "department"],
        "divisions": [row["name"] for row in rows if row["kind"] == "division"],
    }
