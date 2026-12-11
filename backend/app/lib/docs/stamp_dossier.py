import asyncio
import logging

from app.db import query
from app.lib.docs.graph_items import item_exists, move_item
from app.lib.docs.storage_location import (
    faculty_storage_folder,
    relocated_dossier_path,
    stamped_dossier_folder,
)

logger = logging.getLogger("app")


async def stamp_finished_dossier(faculty_id, dossier_id):
    review = await _latest_review(dossier_id)

    if not review:
        return

    person = await faculty_storage_folder(faculty_id)
    stamped = stamped_dossier_folder(person, review["review_type"], review["date_started"])
    docs = await query(
        """SELECT doc.id, doc.file_path
     FROM doc
     JOIN dossier_doc ON dossier_doc.doc_id = doc.id
     WHERE dossier_doc.dossier_id = $1""",
        [dossier_id],
    )

    for row in docs.rows:
        await _move_doc_quietly(row, person, stamped)


async def _latest_review(dossier_id):
    result = await query(
        """SELECT review_type.type AS review_type, review.date_started
     FROM review
     JOIN review_type ON review_type.id = review.type_id
     WHERE review.dossier_id = $1
     ORDER BY review.date_started DESC, review.id DESC
     LIMIT 1""",
        [dossier_id],
    )

    return result.rows[0] if result.rows else None


async def _move_doc_quietly(row, person, stamped):
    """A file SharePoint will not move stays where it is so the dossier can still roll over."""
    try:
        await _move_doc(row, person, stamped)
    except OSError as error:
        logger.warning(
            "Dossier doc %s could not move to %s; its path was left as is: %s",
            row["id"],
            stamped,
            error,
        )


async def _move_doc(row, person, stamped):
    new_path = relocated_dossier_path(row["file_path"], person, stamped)

    if new_path == row["file_path"]:
        return

    try:
        await asyncio.to_thread(move_item, row["file_path"], new_path)
    except OSError as error:
        if "File not found" not in str(error):
            raise

        # The file already moved on an earlier run whose database update failed; only the path is behind.
        if not await asyncio.to_thread(item_exists, new_path):
            logger.warning("Dossier doc %s is missing from SharePoint; its path was left as is", row["id"])
            return

    await query(
        "UPDATE doc SET file_path = $1, updated_at = NOW() WHERE id = $2",
        [new_path, row["id"]],
    )
