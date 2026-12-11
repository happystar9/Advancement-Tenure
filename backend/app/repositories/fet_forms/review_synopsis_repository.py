from app.db import query, with_transaction
from app.repositories.fet_forms.review_doc_repository import remove_review_doc


SYNOPSIS_CATEGORY = "A&T interview synopsis"


async def review_exists(review_id):
    result = await query("SELECT id FROM review WHERE id = $1", [review_id])
    return bool(result.rows)


async def find_synopsis(review_id):
    result = await query(
        """SELECT doc.id, doc.name, doc.file_path, dt.mime, doc.updated_at AS uploaded_at,
                  COALESCE(audit.person_name, TRIM(author.first_name || ' ' || author.last_name)) AS uploaded_by
           FROM doc_review dr
           JOIN doc ON doc.id = dr.doc_id
           JOIN doc_type dt ON dt.id = doc.doctype_id
           JOIN dossier_category dc ON dc.id = doc.category_id
           JOIN faculty author ON author.id = doc.updated_by_faculty_id
           LEFT JOIN LATERAL (
             SELECT person_name
             FROM audit_logs
             WHERE table_name = 'doc' AND row_id = doc.id AND action IN ('add', 'edit')
             ORDER BY created_at DESC, id DESC
             LIMIT 1
           ) audit ON TRUE
           WHERE dr.review_id = $1 AND dc.label = $2
           ORDER BY doc.updated_at DESC, doc.id DESC
           LIMIT 1""",
        [review_id, SYNOPSIS_CATEGORY],
    )
    return result.rows[0] if result.rows else None


async def find_synopsis_text(review_id):
    result = await query("SELECT at_synopsis FROM review WHERE id = $1", [review_id])
    if not result.rows:
        return ""

    return result.rows[0]["at_synopsis"] or ""


async def find_at_forward(review_id):
    """None when the review does not exist, otherwise whether the packet was sent to the Provost."""
    result = await query("SELECT at_forward FROM review WHERE id = $1", [review_id])

    if not result.rows:
        return None

    return bool(result.rows[0]["at_forward"])


async def find_letter_lock(review_id):
    """None when the review does not exist, otherwise whether it was sent to the Provost or ended early."""
    result = await query("SELECT at_forward, ended_early_at FROM review WHERE id = $1", [review_id])

    if not result.rows:
        return None

    row = result.rows[0]

    return {"isAtForward": bool(row["at_forward"]), "isEndedEarly": row["ended_early_at"] is not None}


# at_synopsis_submitted_at is still stamped so builds from before the draft state was removed show the letter.
async def save_synopsis_text(review_id, text, staff_id):
    await query(
        """UPDATE review SET at_synopsis = $2,
                   at_synopsis_submitted_at = COALESCE(at_synopsis_submitted_at, NOW()),
                   updated_at = NOW(),
                   updated_by_staff_id = $3, updated_by_faculty_id = NULL
           WHERE id = $1""",
        [review_id, text or None, staff_id],
    )


async def save_synopsis(review_id, name, file_path, doc_type_name):
    async def write(client):
        category = await client.query(
            "SELECT id FROM dossier_category WHERE label = $1", [SYNOPSIS_CATEGORY]
        )
        doc_type = await client.query("SELECT id FROM doc_type WHERE type = $1", [doc_type_name])
        context = await client.query(
            "SELECT dossier_id FROM review WHERE id = $1", [review_id]
        )
        if not category.rows or not doc_type.rows or not context.rows:
            raise ValueError("Synopsis document metadata is missing")

        existing = await client.query(
            """SELECT doc.id
               FROM doc_review dr
               JOIN doc ON doc.id = dr.doc_id
               WHERE dr.review_id = $1 AND doc.category_id = $2
               ORDER BY doc.updated_at DESC, doc.id DESC LIMIT 1""",
            [review_id, category.rows[0]["id"]],
        )
        if existing.rows:
            await client.query(
                """UPDATE doc SET doctype_id = $1, name = $2, file_path = $3,
                   updated_at = NOW(), updated_by_faculty_id = (
                     SELECT d.faculty_id FROM review r JOIN dossier d ON d.id = r.dossier_id
                     WHERE r.id = $4
                   ) WHERE id = $5""",
                [doc_type.rows[0]["id"], name, file_path, review_id, existing.rows[0]["id"]],
            )
        else:
            inserted = await client.query(
                """INSERT INTO doc (
                     doctype_id, category_id, faculty_id, name, file_path,
                     created_by_faculty_id, updated_by_faculty_id
                   )
                   SELECT $1, $2, d.faculty_id, $3, $4, d.faculty_id, d.faculty_id
                   FROM dossier d WHERE d.id = $5 RETURNING id""",
                [doc_type.rows[0]["id"], category.rows[0]["id"], name, file_path,
                 context.rows[0]["dossier_id"]],
            )
            doc_id = inserted.rows[0]["id"]
            await client.query(
                "INSERT INTO dossier_doc (dossier_id, doc_id) VALUES ($1, $2)",
                [context.rows[0]["dossier_id"], doc_id],
            )
            await client.query(
                """INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
                   SELECT $1, $2, d.faculty_id, d.faculty_id FROM dossier d WHERE d.id = $3""",
                [doc_id, review_id, context.rows[0]["dossier_id"]],
            )

    await with_transaction(write)
    return await find_synopsis(review_id)


async def delete_synopsis(review_id):
    existing = await find_synopsis(review_id)

    if not existing:
        return None

    unused_paths = await remove_review_doc(review_id, existing["id"], existing["file_path"])

    return {"docId": existing["id"], "name": existing["name"], "unusedPaths": unused_paths}
