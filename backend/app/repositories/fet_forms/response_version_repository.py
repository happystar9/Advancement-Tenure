from app.db import with_transaction
from app.lib.fet_forms.packet_lock import lock_packet_open
from app.lib.fet_forms.response_versions import is_unchanged_resubmit
from app.repositories.dossiers.dossier_delete import released_paths, remove_docs


async def _live_versions(client, review_id, actor_id):
    result = await client.query(
        """SELECT resp.id, resp.is_submitted, convert_from(resp.content, 'UTF8') AS content
     FROM response resp
     JOIN doc_review dr ON dr.response_id = resp.id AND dr.doc_id IS NULL
     WHERE dr.review_id = $1
       AND resp.created_by_faculty_id = $2
       AND resp.superseded_at IS NULL
     ORDER BY resp.id DESC""",
        [review_id, actor_id],
    )
    draft = next((row for row in result.rows if not row["is_submitted"]), None)
    submitted = next((row for row in result.rows if row["is_submitted"]), None)

    return draft, submitted


async def _insert_draft(client, review_id, actor_id, content, copy_from_id):
    inserted = await client.query(
        """INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
     VALUES (convert_to($1, 'UTF8'), FALSE, $2, $2)
     RETURNING id""",
        [content, actor_id],
    )
    draft_id = inserted.rows[0]["id"]

    await client.query(
        """INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
     VALUES (NULL, $1, $2, $3, $3)""",
        [review_id, draft_id, actor_id],
    )

    if copy_from_id:
        await client.query(
            """INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
       SELECT doc_id, review_id, $2, $3, $3
       FROM doc_review
       WHERE response_id = $1
         AND doc_id IS NOT NULL""",
            [copy_from_id, draft_id, actor_id],
        )

    return draft_id


async def _update_draft(client, draft_id, actor_id, content):
    await client.query(
        """UPDATE response
     SET content = convert_to($1, 'UTF8'),
         updated_at = NOW(),
         updated_by_faculty_id = $2
     WHERE id = $3
       AND is_submitted = FALSE""",
        [content, actor_id, draft_id],
    )


async def _ensure_draft(client, review_id, actor_id, content=None):
    """The author's draft, started from their submitted version (text and files) when there is no draft yet."""
    draft, submitted = await _live_versions(client, review_id, actor_id)

    if draft:
        if content is not None:
            await _update_draft(client, draft["id"], actor_id, content)

        return draft["id"]

    start = content if content is not None else ((submitted or {}).get("content") or "")

    return await _insert_draft(client, review_id, actor_id, start, (submitted or {}).get("id"))


async def save_draft_response(review_id, actor_id, content):
    async def write(client):
        await lock_packet_open(client, review_id, "save a response")

        return await _ensure_draft(client, review_id, actor_id, content)

    return await with_transaction(write)


async def submit_response(review_id, actor_id, content):
    """Submits the author's draft and supersedes their earlier submitted version.
    Returns the submitted id, whether a new version was made, and whether it replaced one."""
    async def write(client):
        await lock_packet_open(client, review_id, "submit a response")
        draft, submitted = await _live_versions(client, review_id, actor_id)

        if submitted and is_unchanged_resubmit(draft, submitted, content):
            return {"id": submitted["id"], "isNew": False, "isRevision": False}

        draft_id = await _ensure_draft(client, review_id, actor_id, content)

        await client.query(
            """UPDATE response
       SET is_submitted = TRUE,
           updated_at = NOW(),
           updated_by_faculty_id = $2
       WHERE id = $1""",
            [draft_id, actor_id],
        )

        if submitted:
            await client.query(
                "UPDATE response SET superseded_at = NOW() WHERE id = $1 AND superseded_at IS NULL",
                [submitted["id"]],
            )

        return {"id": draft_id, "isNew": True, "isRevision": submitted is not None}

    return await with_transaction(write)


async def attach_response_file(review_id, actor_id, doc_id):
    async def write(client):
        await lock_packet_open(client, review_id, "attach a file to a response")
        draft_id = await _ensure_draft(client, review_id, actor_id)

        await client.query(
            """INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
       VALUES ($1, $2, $3, $4, $4)""",
            [doc_id, review_id, draft_id, actor_id],
        )

    await with_transaction(write)


async def _has_live_attachment(client, review_id, actor_id, doc_id):
    found = await client.query(
        """SELECT 1
     FROM doc_review dr
     JOIN response resp ON resp.id = dr.response_id
     WHERE dr.review_id = $1
       AND dr.doc_id = $2
       AND resp.created_by_faculty_id = $3
       AND resp.superseded_at IS NULL
     LIMIT 1""",
        [review_id, doc_id, actor_id],
    )

    return bool(found.rows)


async def detach_response_file(review_id, actor_id, doc_id):
    """Removes a file from the author's draft. The file itself is deleted only when no submitted
    or earlier version still holds it. Returns the stored paths to delete, or None if not found."""
    async def remove(client):
        await lock_packet_open(client, review_id, "remove a file from a response")

        if not await _has_live_attachment(client, review_id, actor_id, doc_id):
            return None

        draft_id = await _ensure_draft(client, review_id, actor_id)
        await client.query(
            "DELETE FROM doc_review WHERE response_id = $1 AND doc_id = $2",
            [draft_id, doc_id],
        )
        still_linked = await client.query("SELECT 1 FROM doc_review WHERE doc_id = $1 LIMIT 1", [doc_id])

        if still_linked.rows:
            return []

        file_paths = await client.query("SELECT file_path FROM doc WHERE id = $1", [doc_id])
        await remove_docs(client, [doc_id])

        return await released_paths(client, [row["file_path"] for row in file_paths.rows])

    return await with_transaction(remove)
