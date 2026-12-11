"""Writes a decision on one Banner-backed field: the faculty value, whether it is
custom, and the Banner value the decision was made against.
"""

from psycopg.errors import UniqueViolation

from app.errors import HttpError
from app.lib.banner.banner_fields import FACULTY_FIELDS, column_value
from app.repositories.table.board_review_close import (
    BOARD_OUTCOME_FIELDS,
    close_reviews_awaiting_board,
    is_board_outcome_change,
)

ACKNOWLEDGE_SQL = """
INSERT INTO faculty_field_sync (
    faculty_id, field, is_custom, last_banner_value, acknowledged_banner_value,
    updated_at, updated_by_staff_id
)
VALUES ($1, $2, $3, $4, $4, NOW(), $5)
ON CONFLICT (faculty_id, field)
DO UPDATE SET is_custom = EXCLUDED.is_custom,
              last_banner_value = COALESCE(faculty_field_sync.last_banner_value, EXCLUDED.last_banner_value),
              acknowledged_banner_value = EXCLUDED.acknowledged_banner_value,
              updated_at = NOW(),
              updated_by_staff_id = EXCLUDED.updated_by_staff_id
"""

MARK_CUSTOM_SQL = """
INSERT INTO faculty_field_sync (faculty_id, field, is_custom, updated_at, updated_by_staff_id)
VALUES ($1, $2, TRUE, NOW(), $3)
ON CONFLICT (faculty_id, field)
DO UPDATE SET is_custom = TRUE,
              acknowledged_banner_value = faculty_field_sync.last_banner_value,
              updated_at = NOW(),
              updated_by_staff_id = EXCLUDED.updated_by_staff_id
"""

LAST_BANNER_SQL = """
SELECT last_banner_value
FROM faculty_field_sync
WHERE faculty_id = $1 AND field = $2
"""

# No Banner value recorded yet: acknowledge Banner's blank so the next pull,
# which also sends nothing, does not flag the admin's choice.
ACKNOWLEDGE_BLANK_SQL = """
UPDATE faculty_field_sync
SET acknowledged_banner_value = ''
WHERE faculty_id = $1 AND field = $2 AND acknowledged_banner_value IS NULL
"""

CLOSE_OPEN_SQL = """
UPDATE banner_conflict
SET status = 'resolved', resolution = $3, resolved_at = NOW(), resolved_by_staff_id = $4
WHERE status = 'open' AND faculty_id = $1 AND field = ANY($2::text[])
  AND kind IN ('field', 'office')
"""


async def _current_value(client, faculty_id, field):
    if field not in BOARD_OUTCOME_FIELDS:
        return None

    result = await client.query(f"SELECT {field} FROM faculty WHERE id = $1", [faculty_id])

    return result.rows[0][field] if result.rows else None


async def write_faculty_field(client, faculty_id, field, text):
    """Writes one faculty column. A new rank or tenure status closes reviews waiting on the Board."""
    if field not in FACULTY_FIELDS:
        raise HttpError(400, f"Unknown faculty field: {field}")

    old_value = await _current_value(client, faculty_id, field)
    new_value = column_value(field, text)

    try:
        await client.query(f"UPDATE faculty SET {field} = $2 WHERE id = $1", [faculty_id, new_value])
    except UniqueViolation as error:
        raise HttpError(409, f"Another faculty member already has that {field.replace('_', ' ')}") from error

    if is_board_outcome_change(field, old_value, new_value):
        await close_reviews_awaiting_board(client, faculty_id)


async def acknowledge_field(client, faculty_id, field, banner_value, is_custom, staff_id):
    await client.query(ACKNOWLEDGE_SQL, [faculty_id, field, is_custom, banner_value, staff_id])


async def mark_fields_custom(client, faculty_id, fields, staff_id):
    """An admin edit: our value is deliberate, so the current Banner value is acknowledged."""
    for field in fields:
        await client.query(MARK_CUSTOM_SQL, [faculty_id, field, staff_id])

    if fields:
        await client.query(CLOSE_OPEN_SQL, [faculty_id, list(fields), "edited", staff_id])


async def write_custom_field(client, faculty_id, field, text, staff_id):
    """An admin-chosen value Banner pulls leave alone."""
    await write_faculty_field(client, faculty_id, field, text)
    await mark_fields_custom(client, faculty_id, [field], staff_id)
    await client.query(ACKNOWLEDGE_BLANK_SQL, [faculty_id, field])


async def mark_office_custom(client, faculty_id, office, staff_id):
    """An admin changed a chair or dean office by hand, so Banner pulls leave it alone."""
    await mark_fields_custom(client, faculty_id, [office], staff_id)
    await client.query(ACKNOWLEDGE_BLANK_SQL, [faculty_id, office])


async def close_open_conflicts(client, faculty_id, fields, resolution, staff_id):
    await client.query(CLOSE_OPEN_SQL, [faculty_id, list(fields), resolution, staff_id])


async def find_last_banner_value(client, faculty_id, field):
    result = await client.query(LAST_BANNER_SQL, [faculty_id, field])

    return result.rows[0]["last_banner_value"] if result.rows else None


async def revert_field_to_banner(client, faculty_id, field, staff_id):
    result = await client.query(LAST_BANNER_SQL, [faculty_id, field])
    last = result.rows[0]["last_banner_value"] if result.rows else None

    if last is None:
        raise HttpError(409, "Banner has not sent a value for this field yet. Pull from Banner first.")

    await write_faculty_field(client, faculty_id, field, last)
    await acknowledge_field(client, faculty_id, field, last, False, staff_id)
    await client.query(CLOSE_OPEN_SQL, [faculty_id, [field], "reverted", staff_id])
