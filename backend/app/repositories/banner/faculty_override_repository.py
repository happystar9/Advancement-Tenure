"""An admin's choice of track (tenure status) for anyone on the Banner conflicts page.
The value is marked custom so Banner pulls keep it.

Reviewed faculty missing a rank or a rank start date: tenure-line faculty plus anyone
holding a chair or dean office. An admin sets them here, and whatever the admin changes
stays custom so Banner pulls keep it."""

from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.people.tenure_status import TENURE_LINE_STATUSES
from app.repositories.banner.banner_field_sync import write_custom_field

TRACK_FACULTY_SQL = "SELECT first_name, last_name, tenure_status FROM faculty WHERE id = $1 FOR UPDATE"


async def _set_track(client, faculty_id, tenure_status, staff_id):
    found = await client.query(TRACK_FACULTY_SQL, [faculty_id])

    if not found.rows:
        raise HttpError(404, "Faculty member not found")

    current = found.rows[0]

    if (current["tenure_status"] or "") != tenure_status:
        await write_custom_field(client, faculty_id, "tenure_status", tenure_status, staff_id)

    return current


async def set_custom_track(faculty_id, tenure_status, staff_id):
    """Returns the faculty row as it was before the change."""
    return await with_transaction(lambda client: _set_track(client, faculty_id, tenure_status, staff_id))


MISSING_RANK_WHERE = """
FROM faculty f
LEFT JOIN faculty_office o ON o.faculty_id = f.id AND o.ended_on IS NULL
WHERE (NULLIF(TRIM(f.rank), '') IS NULL OR f.rank_started_on IS NULL)
  AND (f.tenure_status = ANY($1::text[]) OR o.faculty_id IS NOT NULL)
"""

LIST_SQL = f"""
SELECT f.id, f.banner_id, f.first_name, f.last_name, f.email, f.department, f.division,
       f.tenure_status, f.banner_job_title, f.rank, f.rank_started_on,
       ARRAY_REMOVE(ARRAY_AGG(DISTINCT o.office), NULL) AS offices
{MISSING_RANK_WHERE}
GROUP BY f.id
ORDER BY LOWER(f.last_name), LOWER(f.first_name), f.id
"""

COUNT_SQL = f"SELECT COUNT(DISTINCT f.id) AS count {MISSING_RANK_WHERE}"

RANK_FACULTY_SQL = "SELECT rank, rank_started_on FROM faculty WHERE id = $1"

async def find_missing_rank_faculty():
    result = await query(LIST_SQL, [list(TENURE_LINE_STATUSES)])

    return result.rows


async def count_missing_rank_faculty():
    result = await query(COUNT_SQL, [list(TENURE_LINE_STATUSES)])

    return result.rows[0]["count"]


async def _set_rank(client, faculty_id, rank, rank_started_on, staff_id):
    found = await client.query(RANK_FACULTY_SQL, [faculty_id])

    if not found.rows:
        raise HttpError(404, "Faculty member not found")

    current = found.rows[0]

    # An unchanged value may still be Banner's, so only what the admin changes is marked custom.
    if (current["rank"] or "").strip() != rank:
        await write_custom_field(client, faculty_id, "rank", rank, staff_id)

    if current["rank_started_on"] != rank_started_on:
        await write_custom_field(client, faculty_id, "rank_started_on", rank_started_on.isoformat(), staff_id)


async def set_custom_rank(faculty_id, rank, rank_started_on, staff_id):
    await with_transaction(lambda client: _set_rank(client, faculty_id, rank, rank_started_on, staff_id))
