from app.db import query, with_transaction
from app.lib.people.ranks import RANKS
from app.lib.people.tenure_status import TENURE_STATUSES
from app.repositories.banner.banner_field_sync import (
    mark_fields_custom,
    revert_field_to_banner,
    write_faculty_field,
)

FACULTY_SQL = """
    SELECT id, first_name, last_name, department, division, tenure_status, rank,
           first_hire_date, rank_started_on, tenure_awarded_on, has_terminal_degree
    FROM faculty
    WHERE id = $1
"""

REVIEWS_SQL = """
    SELECT rt.type, rv.date_started, rv.target_rank, rv.pres_approve, rv.bot_approve
    FROM dossier d
    JOIN review rv ON rv.dossier_id = d.id
    JOIN review_type rt ON rt.id = rv.type_id
    WHERE d.faculty_id = $1
    ORDER BY rv.date_started, rv.id
"""

OVERRIDES_SQL = """
    SELECT field_key, value
    FROM faculty_record_field
    WHERE faculty_id = $1
"""

CHOICES_SQL = """
    SELECT 'division' AS field, division AS value FROM department_division
    UNION
    SELECT 'division', division FROM faculty WHERE COALESCE(division, '') <> ''
    UNION
    SELECT 'department', department FROM faculty WHERE COALESCE(department, '') <> ''
    ORDER BY value
"""

UPSERT_SQL = """
    INSERT INTO faculty_record_field (faculty_id, field_key, value, updated_by_staff_id)
    VALUES ($1, $2, $3, $4)
    ON CONFLICT (faculty_id, field_key)
    DO UPDATE SET value = EXCLUDED.value,
                  updated_at = NOW(),
                  updated_by_staff_id = EXCLUDED.updated_by_staff_id
"""

CUSTOM_SQL = """
    SELECT field, last_banner_value
    FROM faculty_field_sync
    WHERE faculty_id = $1 AND is_custom
"""

TERMINAL_DEGREE_SQL = """
    UPDATE faculty SET has_terminal_degree = $2 WHERE id = $1
"""

DELETE_SQL = """
    DELETE FROM faculty_record_field
    WHERE faculty_id = $1 AND field_key = ANY($2::text[])
"""


async def find_record_source(faculty_id):
    faculty = await query(FACULTY_SQL, [faculty_id])

    if not faculty.rows:
        return None

    reviews = await query(REVIEWS_SQL, [faculty_id])
    overrides = await query(OVERRIDES_SQL, [faculty_id])
    custom = await query(CUSTOM_SQL, [faculty_id])
    choices = await query(CHOICES_SQL)

    return {
        "faculty": faculty.rows[0],
        "reviews": reviews.rows,
        "overrides": {row["field_key"]: row["value"] for row in overrides.rows},
        "custom_columns": {row["field"] for row in custom.rows},
        "banner_values": {row["field"]: row["last_banner_value"] for row in custom.rows},
        "choices": {
            **{
                field: [row["value"] for row in choices.rows if row["field"] == field]
                for field in ("division", "department")
            },
            "rank": list(RANKS),
            "track": list(TENURE_STATUSES),
        },
    }


async def save_record_fields(faculty_id, changes, staff_id):
    async def write(client):
        for key, value in changes["upserts"].items():
            await client.query(UPSERT_SQL, [faculty_id, key, value, staff_id])

        if changes["deletes"]:
            await client.query(DELETE_SQL, [faculty_id, changes["deletes"]])

        for column, text in changes["faculty"].items():
            await write_faculty_field(client, faculty_id, column, text)

        await mark_fields_custom(client, faculty_id, list(changes["faculty"]), staff_id)

        if changes["hasTerminalDegree"] is not None:
            await client.query(TERMINAL_DEGREE_SQL, [faculty_id, changes["hasTerminalDegree"]])

    await with_transaction(write)


async def revert_record_column(faculty_id, column, staff_id):
    await with_transaction(lambda client: revert_field_to_banner(client, faculty_id, column, staff_id))
