"""Applies an accepted Banner change: an office, a new person, or linking a Banner
person to an existing faculty row with the same email.
"""

from psycopg.errors import UniqueViolation

from app.errors import HttpError
from app.lib.banner.banner_fields import CHAIR, DEAN, FACULTY_FIELDS, column_value
from app.lib.banner.banner_sync_plan import banner_values, person_from_stored_row
from app.repositories.banner.banner_field_sync import acknowledge_field
from app.repositories.banner.banner_staging import stage_people

END_OWN_CHAIRS_SQL = """
UPDATE faculty_office
SET ended_on = CURRENT_DATE
WHERE faculty_id = $1 AND office = 'department_chair' AND ended_on IS NULL
  AND department IS DISTINCT FROM $2
"""

START_CHAIR_SQL = """
INSERT INTO faculty_office (faculty_id, office, department, division, started_on)
SELECT f.id, 'department_chair', $2, f.division, CURRENT_DATE
FROM faculty f
WHERE f.id = $1
  AND NOT EXISTS (
      SELECT 1 FROM faculty_office fo
      WHERE fo.faculty_id = $1 AND fo.office = 'department_chair'
        AND fo.department = $2 AND fo.ended_on IS NULL
  )
"""

END_OWN_DEANS_SQL = """
UPDATE faculty_office
SET ended_on = CURRENT_DATE
WHERE faculty_id = $1 AND office = 'division_dean' AND ended_on IS NULL
  AND division IS DISTINCT FROM $2
"""

END_OTHER_DEAN_SQL = """
UPDATE faculty_office
SET ended_on = CURRENT_DATE
WHERE office = 'division_dean' AND ended_on IS NULL AND division = $2 AND faculty_id <> $1
"""

START_DEAN_SQL = """
INSERT INTO faculty_office (faculty_id, office, department, division, started_on)
SELECT $1, 'division_dean', NULL, $2, CURRENT_DATE
WHERE NOT EXISTS (
    SELECT 1 FROM faculty_office fo
    WHERE fo.faculty_id = $1 AND fo.office = 'division_dean'
      AND fo.division = $2 AND fo.ended_on IS NULL
)
"""

EMAIL_OWNER_SQL = "SELECT id FROM faculty WHERE LOWER(email) = $1"

INSERT_PERSON_SQL = f"""
INSERT INTO faculty (banner_id, badger_id, {', '.join(FACULTY_FIELDS)}, role_id, banner_synced_at)
VALUES ($1, $1, {', '.join(f'${index}' for index in range(2, len(FACULTY_FIELDS) + 2))},
        (SELECT id FROM role WHERE name = 'faculty_member'), NOW())
RETURNING id
"""

SET_JOB_TITLE_SQL = "UPDATE faculty SET banner_job_title = $2 WHERE id = $1"

LINK_PERSON_SQL = "UPDATE faculty SET banner_id = $2, badger_id = $2 WHERE id = $1"


async def apply_office(client, faculty_id, office, banner_text):
    """Banner's office replaces ours. A school has one dean, so a new dean ends the old one."""
    place = banner_text or None

    if office == CHAIR:
        await client.query(END_OWN_CHAIRS_SQL, [faculty_id, place])

        if place:
            await client.query(START_CHAIR_SQL, [faculty_id, place])

        return

    await client.query(END_OWN_DEANS_SQL, [faculty_id, place])

    if place:
        await client.query(END_OTHER_DEAN_SQL, [faculty_id, place])
        await client.query(START_DEAN_SQL, [faculty_id, place])


async def add_person(client, banner_row, staff_id):
    person = person_from_stored_row(banner_row)
    owner = await client.query(EMAIL_OWNER_SQL, [person["email"]])

    if owner.rows:
        raise HttpError(409, "That email already belongs to another faculty member")

    values = [column_value(field, person.get(field, "")) for field in FACULTY_FIELDS]

    try:
        result = await client.query(INSERT_PERSON_SQL, [person["banner_id"], *values])
    except UniqueViolation as error:
        raise HttpError(409, "That Banner ID is already in use") from error

    faculty_id = result.rows[0]["id"]
    await client.query(SET_JOB_TITLE_SQL, [faculty_id, person.get("job_title") or None])
    banner = banner_values(person)

    for field, value in banner.items():
        await acknowledge_field(client, faculty_id, field, value, False, staff_id)

    for office in (CHAIR, DEAN):
        if banner[office]:
            await apply_office(client, faculty_id, office, banner[office])

    return faculty_id


async def link_person(client, faculty_id, banner_row):
    """Same person: the existing row takes the Banner ID, then its fields are compared."""
    person = person_from_stored_row(banner_row)

    try:
        await client.query(LINK_PERSON_SQL, [faculty_id, person["banner_id"]])
    except UniqueViolation as error:
        raise HttpError(409, "That Banner ID is already in use") from error

    return await stage_people(client, [person])
