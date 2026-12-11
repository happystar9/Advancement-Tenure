from app.db import query


async def find_current_aa_dossier(faculty_id):
    result = await query(
        """SELECT d.id, d.aa_status, d.submitted_at, d.due_extended_to,
                  rv.id AS review_id, rt.type AS review_type
           FROM dossier d
           LEFT JOIN review rv ON rv.dossier_id = d.id
           LEFT JOIN review_type rt ON rt.id = rv.type_id
           WHERE d.faculty_id = $1
           ORDER BY d.created_date DESC, d.id DESC, rv.date_started DESC NULLS LAST, rv.id DESC
           LIMIT 1""",
        [faculty_id],
    )

    return result.rows[0] if result.rows else None


async def record_aa_decision(dossier_id, from_status, to_status, staff_id, note=None, extension=None):
    result = await query(
        """WITH decided AS (
               UPDATE dossier
               SET aa_status = $3::varchar,
                   aa_decided_at = NOW(),
                   aa_decided_by_staff_id = $4,
                   aa_return_note = CASE WHEN $3::varchar = 'returned' THEN $5 ELSE aa_return_note END,
                   due_extended_to = COALESCE($6::date, due_extended_to),
                   submitted_at = CASE WHEN $3::varchar = 'returned' THEN NULL ELSE submitted_at END
               WHERE id = $1
                 AND aa_status = $2
               RETURNING id
           ), noted AS (
               INSERT INTO dossier_return_note (dossier_id, note, staff_id)
               SELECT id, $5, $4
               FROM decided
               WHERE $3::varchar = 'returned'
                 AND $5::text IS NOT NULL
           )
           SELECT id FROM decided""",
        [dossier_id, from_status, to_status, staff_id, note, extension],
    )

    return bool(result.rows)


async def set_due_extension(dossier_id, extension):
    result = await query(
        """UPDATE dossier
           SET due_extended_to = $2::date
           WHERE id = $1
           RETURNING due_extended_to""",
        [dossier_id, extension],
    )

    return bool(result.rows)
