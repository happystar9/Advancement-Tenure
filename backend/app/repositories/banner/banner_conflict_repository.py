from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.banner.banner_fields import is_office_field
from app.lib.banner.banner_conflicts import (
    ADD,
    KEEP_OURS,
    MARK_LEFT,
    MARK_RETURNED,
    RESTORE,
    SAME_PERSON,
    USE_BANNER,
    choice_error,
    resolution_for,
)
from app.repositories.banner.banner_apply import add_person, apply_office, link_person
from app.repositories.banner.banner_field_sync import acknowledge_field, write_custom_field, write_faculty_field
from app.repositories.banner.faculty_override_repository import count_missing_rank_faculty
from app.repositories.people.departed_faculty import mark_left, mark_returned

LIST_SQL = """
SELECT c.id, c.kind, c.banner_id, c.faculty_id, c.field, c.our_value, c.banner_value,
       c.banner_row, c.detected_at, f.first_name, f.last_name, f.email, f.tenure_status, f.left_on
FROM banner_conflict c
LEFT JOIN faculty f ON f.id = c.faculty_id
WHERE CASE WHEN $1::text = 'ignored'
           THEN c.status = 'resolved' AND c.resolution = 'ignored'
           ELSE c.status = 'open'
      END
"""

SUMMARY_SQL = """
SELECT
    COUNT(*) FILTER (WHERE status = 'open') AS open,
    COUNT(*) FILTER (WHERE status = 'open' AND kind IN ('field', 'office')) AS changes,
    COUNT(*) FILTER (WHERE status = 'open' AND kind = 'new_person') AS new_people,
    COUNT(*) FILTER (WHERE status = 'open' AND kind = 'email_collision') AS email_collisions,
    COUNT(*) FILTER (WHERE status = 'open' AND kind IN ('departed', 'returned')) AS departures,
    COUNT(*) FILTER (WHERE status = 'resolved' AND resolution = 'ignored') AS ignored
FROM banner_conflict
"""

FIND_SQL = """
SELECT id, kind, banner_id, faculty_id, field, banner_value, banner_row, status, resolution
FROM banner_conflict
WHERE id = $1
FOR UPDATE
"""

RESOLVE_SQL = """
UPDATE banner_conflict
SET status = 'resolved', resolution = $2, resolved_at = NOW(), resolved_by_staff_id = $3,
    faculty_id = COALESCE($4::int, faculty_id)
WHERE id = $1
"""

RESTORE_SQL = """
UPDATE banner_conflict
SET status = 'open', resolution = NULL, resolved_at = NULL, resolved_by_staff_id = NULL
WHERE id = $1
"""


async def find_conflicts(status):
    result = await query(LIST_SQL, [status])

    return result.rows


async def find_conflict_summary():
    row = (await query(SUMMARY_SQL)).rows[0]

    return {
        "open": row["open"],
        "changes": row["changes"],
        "newPeople": row["new_people"],
        "emailCollisions": row["email_collisions"],
        "departures": row["departures"],
        "ignored": row["ignored"],
        "missingRank": await count_missing_rank_faculty(),
    }


async def _apply_value_choice(client, conflict, choice, staff_id):
    faculty_id = conflict["faculty_id"]
    field = conflict["field"]
    banner_value = conflict["banner_value"] or ""

    if choice == USE_BANNER and is_office_field(field):
        await apply_office(client, faculty_id, field, banner_value)
    elif choice == USE_BANNER:
        await write_faculty_field(client, faculty_id, field, banner_value)

    await acknowledge_field(client, faculty_id, field, banner_value, choice == KEEP_OURS, staff_id)


async def _add_with_track(client, banner_row, staff_id, track):
    """Adds a Banner person; a track the admin chose instead of Banner's is marked custom."""
    faculty_id = await add_person(client, banner_row, staff_id)

    if track and track != (banner_row or {}).get("tenure_status"):
        await write_custom_field(client, faculty_id, "tenure_status", track, staff_id)

    return faculty_id


async def _resolve_one(client, conflict_id, choice, staff_id, track):
    found = await client.query(FIND_SQL, [conflict_id])

    if not found.rows:
        raise HttpError(404, "Conflict not found")

    conflict = found.rows[0]
    error = choice_error(conflict, choice)

    if error:
        raise HttpError(409, error)

    if choice == RESTORE:
        await client.query(RESTORE_SQL, [conflict_id])
        return

    faculty_id = None

    if conflict["kind"] in ("field", "office"):
        await _apply_value_choice(client, conflict, choice, staff_id)
    elif choice == MARK_LEFT:
        await mark_left(client, conflict["faculty_id"])
    elif choice == MARK_RETURNED:
        await mark_returned(client, conflict["faculty_id"])
    elif choice == ADD:
        faculty_id = await _add_with_track(client, conflict["banner_row"], staff_id, track)

    await client.query(RESOLVE_SQL, [conflict_id, resolution_for(choice), staff_id, faculty_id])

    if choice == SAME_PERSON:
        await link_person(client, conflict["faculty_id"], conflict["banner_row"])


async def resolve_conflict(conflict_id, choice, staff_id, track=None):
    """Each conflict resolves in its own transaction so one failure does not undo others.
    track only applies to Add: the new person's track when the admin picked one.
    """
    await with_transaction(lambda client: _resolve_one(client, conflict_id, choice, staff_id, track))
