from app.db import query, with_transaction
from app.errors import HttpError
from app.repositories.dossiers.dossier_delete import released_paths, remove_docs, remove_replaced_doc
from app.repositories.fet_forms.form_d_acknowledgment_repository import (
    acknowledge_submitting_lead,
    clear_form_d_acks,
)
from app.repositories.fet_forms.form_doc_repository import mark_doc_submitted
from app.lib.fet_forms.packet_lock import lock_packet_open
from app.repositories.row_values import prop


KIND_GROUP = "group"
KIND_ADDITIONAL = "additional"

SELECT_SQL = """
  SELECT
    id,
    review_id,
    kind,
    owner_faculty_id,
    source,
    status,
    payload,
    doc_id,
    pdf_path,
    submitted_at,
    created_at,
    updated_at,
    created_by_faculty_id,
    updated_by_faculty_id
  FROM comprehensive_review
"""

ADDITIONAL_SELECT_SQL = """
  SELECT
    cr.id,
    cr.review_id,
    cr.kind,
    cr.owner_faculty_id,
    cr.source,
    cr.status,
    cr.payload,
    cr.doc_id,
    cr.submitted_at,
    cr.created_at,
    cr.updated_at,
    cr.created_by_faculty_id,
    cr.updated_by_faculty_id,
    TRIM(owner.first_name || ' ' || owner.last_name) AS owner_name,
    role.name AS role_name,
    COALESCE(fr.removed_at IS NOT NULL, FALSE) AS is_owner_removed
  FROM comprehensive_review cr
  JOIN faculty owner ON owner.id = cr.owner_faculty_id
  LEFT JOIN fac_review fr
    ON fr.review_id = cr.review_id
   AND fr.fac_id = cr.owner_faculty_id
  LEFT JOIN role ON role.id = fr.role_id
  WHERE cr.review_id = $1
    AND cr.kind = 'additional'
"""


def _stored_paths(file_path, existing):
    return [path for path in (file_path, existing.get("pdf_path")) if path]


async def find_by_review_id(review_id):
    result = await query(
        f"{SELECT_SQL} WHERE review_id = $1 AND kind = '{KIND_GROUP}'",
        [review_id],
    )

    return result.rows[0] if result.rows else None


async def find_additional_by_review_id(review_id):
    result = await query(
        f"{ADDITIONAL_SELECT_SQL} ORDER BY owner.last_name, owner.first_name, cr.id",
        [review_id],
    )

    return result.rows


async def find_own_additional(review_id, faculty_id):
    result = await query(
        f"{ADDITIONAL_SELECT_SQL} AND cr.owner_faculty_id = $2",
        [review_id, faculty_id],
    )

    return result.rows[0] if result.rows else None


async def insert_draft(
    client,
    review_id,
    source,
    payload,
    doc_id,
    actor_id,
    kind=KIND_GROUP,
    owner_faculty_id=None,
):
    result = await client.query(
        """INSERT INTO comprehensive_review (
        review_id, kind, owner_faculty_id, source, status, payload, doc_id,
        created_by_faculty_id, updated_by_faculty_id
     )
     VALUES ($1, $2, $3, $4, 'draft', $5, $6, $7, $7)
     RETURNING *""",
        [review_id, kind, owner_faculty_id, source, payload, doc_id, actor_id],
    )

    return result.rows[0]


async def update_draft(client, id, source, payload, doc_id, actor_id, from_status="draft"):
    result = await client.query(
        """UPDATE comprehensive_review
     SET source = $1,
         payload = $2,
         doc_id = $3,
         status = 'draft',
         submitted_at = NULL,
         updated_at = NOW(),
         updated_by_faculty_id = $4
     WHERE id = $5 AND status = $6
     RETURNING *""",
        [source, payload, doc_id, actor_id, id, from_status],
    )

    if not result.rows:
        raise HttpError(409, "The review is no longer editable")

    return result.rows[0]


async def save_draft(
    review_id,
    source,
    payload,
    doc_id,
    actor_id,
    existing,
    kind=KIND_GROUP,
    owner_faculty_id=None,
):
    """Saves the draft and deletes the doc it replaced. Returns {"row", "unusedPaths"}."""

    async def write_draft(client):
        if not existing:
            row = await insert_draft(
                client,
                review_id,
                source,
                payload,
                doc_id,
                actor_id,
                kind,
                owner_faculty_id,
            )

            return {"row": row, "unusedPaths": []}

        locked = await client.query(
            "SELECT doc_id FROM comprehensive_review WHERE id = $1 FOR UPDATE",
            [prop(existing, "id")],
        )
        old_doc_id = locked.rows[0]["doc_id"] if locked.rows else None
        row = await update_draft(
            client,
            prop(existing, "id"),
            source,
            payload,
            doc_id,
            actor_id,
        )

        if kind == KIND_GROUP:
            await clear_form_d_acks(client, review_id)

        return {"row": row, "unusedPaths": await remove_replaced_doc(client, old_doc_id, doc_id)}

    return await with_transaction(write_draft)


async def submit_row(existing, actor_id):
    async def submit(client):
        result = await client.query(
            """UPDATE comprehensive_review
       SET status = 'submitted',
           submitted_at = NOW(),
           updated_at = NOW(),
           updated_by_faculty_id = $1
       WHERE id = $2 AND status = 'draft'
       RETURNING *""",
            [actor_id, prop(existing, "id")],
        )

        if not result.rows:
            raise HttpError(409, "The review is no longer a draft")
        row = result.rows[0]
        await mark_doc_submitted(client, row.get("doc_id"))
        if row.get("kind") == KIND_GROUP:
            await acknowledge_submitting_lead(client, row["review_id"], actor_id)

        return row

    return await with_transaction(submit)


async def reopen_group_review(review_id, actor_id):
    async def reopen(client):
        await lock_packet_open(client, review_id, "reopen a review")

        result = await client.query(
            f"{SELECT_SQL} WHERE review_id = $1 AND kind = 'group' FOR UPDATE",
            [review_id],
        )
        if not result.rows:
            raise HttpError(404, "Comprehensive review not found")
        existing = result.rows[0]
        if existing["status"] != "submitted":
            raise HttpError(409, "Only a submitted comprehensive review can be reopened")

        row = await update_draft(
            client, existing["id"], existing["source"], existing.get("payload"),
            existing.get("doc_id"), actor_id, from_status="submitted",
        )
        if existing.get("doc_id"):
            await client.query(
                "UPDATE doc SET is_submitted = FALSE, updated_at = NOW() WHERE id = $1",
                [existing["doc_id"]],
            )
        await clear_form_d_acks(client, review_id)
        return row

    return await with_transaction(reopen)


async def delete_group_file(review_id):
    async def remove_file(client):
        await lock_packet_open(client, review_id, "change a review")

        result = await client.query(
            f"{SELECT_SQL} WHERE review_id = $1 AND kind = 'group' FOR UPDATE",
            [review_id],
        )
        if not result.rows:
            raise HttpError(404, "Comprehensive review not found")

        existing = result.rows[0]
        if existing.get("source") != "file":
            raise HttpError(409, "Only an uploaded PDF can be deleted")

        doc_id = existing.get("doc_id")
        file_path = None
        if doc_id:
            path_result = await client.query(
                "SELECT file_path FROM doc WHERE id = $1",
                [doc_id],
            )
            file_path = path_result.rows[0]["file_path"] if path_result.rows else None

        await client.query(
            "DELETE FROM comprehensive_review WHERE id = $1 AND kind = 'group'",
            [existing["id"]],
        )
        if doc_id:
            await remove_docs(client, [doc_id])
        await clear_form_d_acks(client, review_id)

        return {
            "id": existing["id"],
            "unusedPaths": await released_paths(client, _stored_paths(file_path, existing)) or [],
        }

    return await with_transaction(remove_file)


async def delete_own_additional_review(review_id, faculty_id):
    async def remove_review(client):
        await lock_packet_open(client, review_id, "change a review")

        result = await client.query(
            f"""{SELECT_SQL}
       WHERE review_id = $1
         AND kind = 'additional'
         AND owner_faculty_id = $2
       FOR UPDATE""",
            [review_id, faculty_id],
        )
        if not result.rows:
            return None

        existing = result.rows[0]
        doc_id = existing.get("doc_id")
        file_path = None
        if doc_id:
            path_result = await client.query(
                "SELECT file_path FROM doc WHERE id = $1",
                [doc_id],
            )
            file_path = path_result.rows[0]["file_path"] if path_result.rows else None

        await client.query(
            """DELETE FROM comprehensive_review
       WHERE id = $1
         AND kind = 'additional'
         AND owner_faculty_id = $2""",
            [existing["id"], faculty_id],
        )
        if doc_id:
            await remove_docs(client, [doc_id])

        return {
            "id": existing["id"],
            "unusedPaths": await released_paths(client, _stored_paths(file_path, existing)) or [],
        }

    return await with_transaction(remove_review)


async def has_draft_additional_review(review_id, faculty_id):
    result = await query(
        """SELECT 1
     FROM comprehensive_review
     WHERE review_id = $1
       AND kind = 'additional'
       AND owner_faculty_id = $2
       AND status = 'draft'""",
        [review_id, faculty_id],
    )

    return bool(result.rows)
