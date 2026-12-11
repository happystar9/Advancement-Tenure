"""Chair and dean offices set by hand from the access page. Banner also sets these,
so every hand change marks the office custom and the access page shows where it
differs from what Banner last sent.
"""

from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.banner.banner_fields import CHAIR
from app.lib.people.names import full_name
from app.repositories.banner.banner_apply import apply_office
from app.repositories.banner.banner_field_sync import (
    acknowledge_field,
    close_open_conflicts,
    find_last_banner_value,
    mark_office_custom,
)

FACULTY_NAME_SQL = "SELECT first_name, last_name FROM faculty WHERE id = $1"

OPEN_CHAIR_SQL = """
SELECT id FROM faculty_office
WHERE faculty_id = $1 AND office = 'department_chair' AND department = $2 AND ended_on IS NULL
"""

OPEN_DEAN_SQL = """
SELECT id, faculty_id FROM faculty_office
WHERE office = 'division_dean' AND division = $1 AND ended_on IS NULL
FOR UPDATE
"""

# The chair's division is the one most faculty in that department sit in, else the chair's own.
START_CHAIR_SQL = """
INSERT INTO faculty_office (faculty_id, office, department, division, started_on)
SELECT f.id, 'department_chair', $2, COALESCE((
    SELECT other.division FROM faculty other
    WHERE other.department = $2 AND other.division IS NOT NULL
    GROUP BY other.division
    ORDER BY COUNT(*) DESC, other.division
    LIMIT 1
), f.division), CURRENT_DATE
FROM faculty f
WHERE f.id = $1
"""

START_DEAN_SQL = """
INSERT INTO faculty_office (faculty_id, office, department, division, started_on)
VALUES ($1, 'division_dean', NULL, $2, CURRENT_DATE)
"""

END_OFFICE_SQL = """
UPDATE faculty_office
SET ended_on = CURRENT_DATE
WHERE id = $1 AND office = $2 AND ended_on IS NULL
RETURNING faculty_id
"""


async def _require_faculty(client, faculty_id):
    if not (await client.query(FACULTY_NAME_SQL, [faculty_id])).rows:
        raise HttpError(404, "That faculty member was not found")


async def _start_chair(client, faculty_id, department):
    if (await client.query(OPEN_CHAIR_SQL, [faculty_id, department])).rows:
        raise HttpError(409, f"That person is already chair of {department}")

    await client.query(START_CHAIR_SQL, [faculty_id, department])

    return [faculty_id]


async def _start_dean(client, faculty_id, division):
    """A division has one dean, so the current dean's term ends."""
    current = (await client.query(OPEN_DEAN_SQL, [division])).rows

    if any(row["faculty_id"] == faculty_id for row in current):
        raise HttpError(409, f"That person is already dean of {division}")

    for row in current:
        await client.query(END_OFFICE_SQL, [row["id"], "division_dean"])

    await client.query(START_DEAN_SQL, [faculty_id, division])

    return [faculty_id, *(row["faculty_id"] for row in current)]


async def grant_office(faculty_id, office, place, staff_id):
    """Returns the faculty ids whose office changed."""
    async def grant(client):
        await _require_faculty(client, faculty_id)

        if office == CHAIR:
            changed = await _start_chair(client, faculty_id, place)
        else:
            changed = await _start_dean(client, faculty_id, place)

        for changed_id in changed:
            await mark_office_custom(client, changed_id, office, staff_id)

        return changed

    return await with_transaction(grant)


async def end_office(office_id, office, staff_id):
    """Returns the faculty id whose office ended."""
    async def end(client):
        ended = (await client.query(END_OFFICE_SQL, [office_id, office])).rows

        if not ended:
            raise HttpError(404, "That office is not current")

        faculty_id = ended[0]["faculty_id"]
        await mark_office_custom(client, faculty_id, office, staff_id)

        return faculty_id

    return await with_transaction(end)


async def match_office_to_banner(faculty_id, office, staff_id):
    """Sets the person's chair or dean office to what Banner last sent. Returns that value."""
    async def match(client):
        last = await find_last_banner_value(client, faculty_id, office)

        if last is None:
            raise HttpError(409, "Banner has not sent a value for this person yet. Pull from Banner first.")

        await apply_office(client, faculty_id, office, last)
        await acknowledge_field(client, faculty_id, office, last, False, staff_id)
        await close_open_conflicts(client, faculty_id, [office], "reverted", staff_id)

        return last

    return await with_transaction(match)


async def find_faculty_name(faculty_id):
    rows = (await query(FACULTY_NAME_SQL, [faculty_id])).rows

    if not rows:
        return None

    return full_name(rows[0]["first_name"], rows[0]["last_name"])
