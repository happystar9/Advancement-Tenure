from app.db import with_transaction
from app.repositories.dossiers.dossier_delete import released_paths, remove_docs


async def attach_review_doc(client, review_id, doc_id, actor_id):
    await client.query(
        """INSERT INTO doc_review (
        doc_id, review_id, created_by_faculty_id, updated_by_faculty_id
     )
     VALUES ($1, $2, $3, $3)""",
        [doc_id, review_id, actor_id],
    )


async def replace_review_doc_file(client, doc_id, name, file_path, actor_id):
    await client.query(
        """UPDATE doc
     SET name = $1,
         file_path = $2,
         updated_at = NOW(),
         updated_by_faculty_id = $3
     WHERE id = $4""",
        [name, file_path, actor_id, doc_id],
    )


async def remove_review_doc(review_id, doc_id, file_path, also_in_transaction=None):
    """Detaches and deletes the doc in one transaction; returns the stored paths nothing else uses."""

    async def remove(client):
        await client.query(
            "DELETE FROM doc_review WHERE doc_id = $1 AND review_id = $2",
            [doc_id, review_id],
        )
        await remove_docs(client, [doc_id])

        if also_in_transaction:
            await also_in_transaction(client)

        return await released_paths(client, [file_path])

    unused_paths = await with_transaction(remove)

    return unused_paths or []
