"""Writes a Banner pull as conflicts for review. A pull never changes faculty data;
it records what Banner sent and opens or updates conflicts."""

import json

from app.db import query
from app.lib.banner.banner_fields import FACULTY_FIELDS
from app.lib.banner.banner_sync_plan import office_values_by_faculty, plan_sync

FACULTY_SQL = f"SELECT id, banner_id, left_on, banner_synced_at, {', '.join(FACULTY_FIELDS)} FROM faculty"

OFFICES_SQL = """
SELECT faculty_id, office, department, division
FROM faculty_office
WHERE ended_on IS NULL
"""

ACKNOWLEDGED_SQL = """
SELECT faculty_id, field, acknowledged_banner_value
FROM faculty_field_sync
WHERE acknowledged_banner_value IS NOT NULL
"""

IGNORED_SQL = """
SELECT DISTINCT banner_id
FROM banner_conflict
WHERE status = 'resolved' AND resolution = 'ignored'
  AND kind IN ('new_person', 'email_collision')
"""

DEPARTURE_DECISIONS_SQL = """
SELECT faculty_id, kind, resolution, MAX(resolved_at) AS resolved_at
FROM banner_conflict
WHERE status = 'resolved' AND kind IN ('departed', 'returned') AND faculty_id IS NOT NULL
GROUP BY faculty_id, kind, resolution
"""

SAVE_LAST_SQL = """
INSERT INTO faculty_field_sync (faculty_id, field, last_banner_value)
SELECT * FROM UNNEST($1::int[], $2::text[], $3::text[])
ON CONFLICT (faculty_id, field)
DO UPDATE SET last_banner_value = EXCLUDED.last_banner_value
"""

UPSERT_CONFLICTS_SQL = """
INSERT INTO banner_conflict (kind, banner_id, faculty_id, field, our_value, banner_value, banner_row)
SELECT c.kind, c.banner_id, c.faculty_id, c.field, c.our_value, c.banner_value, c.banner_row::jsonb
FROM UNNEST($1::text[], $2::text[], $3::int[], $4::text[], $5::text[], $6::text[], $7::text[])
  AS c(kind, banner_id, faculty_id, field, our_value, banner_value, banner_row)
ON CONFLICT (kind, banner_id, field) WHERE status = 'open'
DO UPDATE SET
    faculty_id = EXCLUDED.faculty_id,
    our_value = EXCLUDED.our_value,
    detected_at = CASE
        WHEN banner_conflict.banner_value IS DISTINCT FROM EXCLUDED.banner_value THEN NOW()
        ELSE banner_conflict.detected_at
    END,
    banner_value = EXCLUDED.banner_value,
    banner_row = EXCLUDED.banner_row
RETURNING (xmax = 0) AS is_new
"""

CLEAR_STALE_SQL = """
UPDATE banner_conflict
SET status = 'resolved', resolution = 'cleared', resolved_at = NOW()
WHERE status = 'open'
  AND (banner_id = ANY($1::text[]) OR ($5::boolean AND kind IN ('departed', 'returned')))
  AND (kind, banner_id, field) NOT IN (
      SELECT * FROM UNNEST($2::text[], $3::text[], $4::text[])
  )
"""

MARK_SYNCED_SQL = """
UPDATE faculty f
SET banner_synced_at = NOW(), banner_job_title = s.job_title
FROM UNNEST($1::int[], $2::text[]) AS s(id, job_title)
WHERE f.id = s.id
"""

OPEN_COUNT_SQL = "SELECT COUNT(*) AS count FROM banner_conflict WHERE status = 'open'"


def _acknowledged_by_faculty(rows):
    acknowledged = {}

    for row in rows:
        acknowledged.setdefault(row["faculty_id"], {})[row["field"]] = row["acknowledged_banner_value"]

    return acknowledged


def _departure_decisions(rows):
    decisions = {}

    for row in rows:
        decisions.setdefault(row["faculty_id"], {})[(row["kind"], row["resolution"])] = row["resolved_at"]

    return decisions


async def _load_known(client):
    faculty = (await client.query(FACULTY_SQL)).rows
    offices = (await client.query(OFFICES_SQL)).rows
    acknowledged = (await client.query(ACKNOWLEDGED_SQL)).rows
    ignored = (await client.query(IGNORED_SQL)).rows
    decisions = (await client.query(DEPARTURE_DECISIONS_SQL)).rows

    return {
        "faculty_by_banner_id": {row["banner_id"]: row for row in faculty},
        "faculty_id_by_email": {(row["email"] or "").lower(): row["id"] for row in faculty},
        "offices_by_faculty": office_values_by_faculty(offices),
        "acknowledged_by_faculty": _acknowledged_by_faculty(acknowledged),
        "ignored_banner_ids": {row["banner_id"] for row in ignored},
        "departure_decisions": _departure_decisions(decisions),
    }


async def _save_last_values(client, sync_rows):
    if not sync_rows:
        return

    await client.query(SAVE_LAST_SQL, [list(column) for column in zip(*sync_rows)])


async def _upsert_conflicts(client, conflicts):
    if not conflicts:
        return 0

    columns = ("kind", "banner_id", "faculty_id", "field", "our_value", "banner_value")
    values = [[conflict[column] for conflict in conflicts] for column in columns]
    rows = [None if c["banner_row"] is None else json.dumps(c["banner_row"]) for c in conflicts]
    result = await client.query(UPSERT_CONFLICTS_SQL, [*values, rows])

    return sum(1 for row in result.rows if row["is_new"])


async def _clear_stale(client, plan, is_full_pull):
    """Closes open conflicts this pull no longer raises. Departures are only re-checked
    on a full pull, so a single-person stage leaves them open.
    """
    conflicts = plan["conflicts"]

    await client.query(CLEAR_STALE_SQL, [
        plan["seen_banner_ids"],
        [conflict["kind"] for conflict in conflicts],
        [conflict["banner_id"] for conflict in conflicts],
        [conflict["field"] for conflict in conflicts],
        is_full_pull,
    ])


async def stage_people(client, people, pulled_ids=None):
    """Records a pull for these people inside the caller's transaction. A full pull
    passes pulled_ids, every Banner ID it returned, so departures can be flagged.
    """
    plan = plan_sync(people, await _load_known(client), pulled_ids)

    await _save_last_values(client, plan["sync_rows"])
    new_conflicts = await _upsert_conflicts(client, plan["conflicts"])
    await _clear_stale(client, plan, pulled_ids is not None)

    if plan["matched_ids"]:
        await client.query(MARK_SYNCED_SQL, [plan["matched_ids"], plan["job_titles"]])

    open_count = (await client.query(OPEN_COUNT_SQL)).rows[0]["count"]

    return {
        **plan["counts"],
        "newConflicts": new_conflicts,
        "openConflicts": open_count,
        "officeSkipped": plan["office_skipped"],
    }


async def find_department_divisions():
    result = await query("SELECT department_code, division FROM department_division")

    return {row["department_code"]: row["division"] for row in result.rows}
