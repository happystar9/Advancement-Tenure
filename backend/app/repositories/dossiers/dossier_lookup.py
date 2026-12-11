from app.db import query
from app.lib.docs.stamp_dossier import stamp_finished_dossier
from app.lib.dossiers.dossier_finished import is_dossier_finished
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.dossiers.dossier_contents import display_category_label
from app.repositories.dossiers.dossier_rows import FacultyName, FilePath
from app.repositories.dossiers.return_notes_sql import return_notes_sql


# First key of the per-faculty advisory lock; the second key is the faculty id.
DOSSIER_LOCK_KEY = 4_206_002


# The transaction-scoped lock makes two first uploads for the same person share one new dossier.
async def ensure_dossier_id(client, faculty_id):
    await client.query("SELECT pg_advisory_xact_lock($1::int, $2::int)", [DOSSIER_LOCK_KEY, faculty_id])

    dossier_result = await client.query(
        """SELECT id
     FROM dossier
     WHERE faculty_id = $1
     ORDER BY created_date DESC, id DESC
     LIMIT 1""",
        [faculty_id],
    )

    if dossier_result.rows and dossier_result.rows[0]:
        return dossier_result.rows[0]["id"]

    created = await client.query(
        """INSERT INTO dossier (faculty_id, created_date)
     VALUES ($1, CURRENT_DATE)
     RETURNING id""",
        [faculty_id],
    )

    return created.rows[0]["id"]


async def ensure_current_dossier(faculty_id):
    dossier = await find_latest_dossier(faculty_id)

    if not dossier:
        return await create_new_dossier(faculty_id)

    review = await find_dossier_review(dossier["id"])

    if not is_dossier_finished(dossier, review, await load_academic_semesters() if review else []):
        return dossier

    await stamp_finished_dossier(faculty_id, dossier["id"])

    return await create_new_dossier(faculty_id, needs_cycle_choice=True)


async def find_faculty_by_id(faculty_id):
    result = await query(
        "SELECT id, first_name, last_name FROM faculty WHERE id = $1",
        [faculty_id],
    )
    row = result.rows[0] if result.rows else None

    if not row:
        return None

    return FacultyName(
        id=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
    ).model_dump()


def submitted_at_value(value):
    if not value:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return str(value)


async def find_latest_dossier(faculty_id):
    result = await query(
        f"""SELECT id, submitted_at, needs_cycle_choice, aa_status, aa_decided_at, aa_return_note, due_extended_to,
            {return_notes_sql("dossier")} AS aa_return_notes
     FROM dossier
     WHERE faculty_id = $1
     ORDER BY created_date DESC, id DESC
     LIMIT 1""",
        [faculty_id],
    )

    if not result.rows:
        return None

    row = result.rows[0]

    return _dossier_summary(row)


async def create_new_dossier(faculty_id, needs_cycle_choice=False):
    result = await query(
        """INSERT INTO dossier (faculty_id, created_date, needs_cycle_choice)
           VALUES ($1, CURRENT_DATE, $2)
           RETURNING id, submitted_at, needs_cycle_choice, aa_status, aa_decided_at, aa_return_note, due_extended_to""",
        [faculty_id, needs_cycle_choice],
    )

    return _dossier_summary(result.rows[0])


def _dossier_summary(row):
    return {
        "id": row.get("id"),
        "submittedAt": submitted_at_value(row.get("submitted_at")),
        "needsCycleChoice": bool(row.get("needs_cycle_choice")),
        "aaStatus": row.get("aa_status"),
        "aaDecidedAt": submitted_at_value(row.get("aa_decided_at")),
        "aaReturnNote": row.get("aa_return_note"),
        "aaReturnNotes": row.get("aa_return_notes") or [],
        "dueExtendedTo": submitted_at_value(row.get("due_extended_to")),
    }


async def find_dossier_review(dossier_id):
    result = await query(
        """
        SELECT
            rv.id,
            review_type.type,
            rv.fet_forward,
            rv.provost_forward,
            rv.at_forward,
            rv.at_changed_at,
            rv.pres_approve,
            rv.pres_changed_at,
            rv.bot_approve,
            rv.bot_changed_at,
            rv.ended_early_at
        FROM review rv
        JOIN review_type ON review_type.id = rv.type_id
        WHERE rv.dossier_id = $1
        ORDER BY rv.date_started DESC, rv.id DESC
        LIMIT 1
        """,
        [dossier_id],
    )

    return result.rows[0] if result.rows else None


async def mark_training_complete(faculty_id):
    updated = await query(
        """UPDATE dossier
           SET training_completed = TRUE
         WHERE id = (
             SELECT id
             FROM dossier
             WHERE faculty_id = $1
             ORDER BY created_date DESC, id DESC
             LIMIT 1
         )
         RETURNING id""",
        [faculty_id],
    )

    if updated.rows:
        return

    await query(
        """INSERT INTO dossier (faculty_id, created_date, training_completed)
           VALUES ($1, CURRENT_DATE, TRUE)""",
        [faculty_id],
    )


async def mark_dossier_submitted(dossier_id, aa_status=None):
    result = await query(
        """UPDATE dossier
     SET submitted_at = NOW(),
         aa_status = $2,
         aa_decided_at = NULL,
         aa_decided_by_staff_id = NULL
     WHERE id = $1
       AND submitted_at IS NULL
     RETURNING submitted_at""",
        [dossier_id, aa_status],
    )

    if not result.rows:
        return None

    return submitted_at_value(result.rows[0].get("submitted_at"))


async def find_category_by_id(category_id):
    result = await query(
        "SELECT id, label FROM dossier_category WHERE id = $1",
        [category_id],
    )

    if not result.rows:
        return None

    row = result.rows[0]
    row["label"] = display_category_label(row.get("label"))
    return row


async def find_doc_type_id(doc_type):
    result = await query(
        "SELECT id FROM doc_type WHERE type = $1",
        [doc_type],
    )

    if not result.rows:
        return None

    return result.rows[0].get("id")


async def find_doc_content(doc_id):
    result = await query(
        """SELECT
       doc.id,
       doc.name,
       doc.file_path,
       doc_type.mime,
       doc_type.type AS doc_type,
       faculty.id AS faculty_id,
       faculty.first_name,
       faculty.last_name,
       faculty.email
     FROM doc
     JOIN doc_type ON doc_type.id = doc.doctype_id
     LEFT JOIN faculty ON faculty.id = doc.faculty_id
     WHERE doc.id = $1""",
        [doc_id],
    )

    return result.rows[0] if result.rows else None

async def find_all_file_paths():
    result = await query(
        "SELECT id, file_path FROM doc"
    )

    return [
        FilePath(docId=row["id"], filePath=row["file_path"]).model_dump()
        for row in result.rows
    ]
