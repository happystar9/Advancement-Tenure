from app.db import query


async def find_storage_folder_row(faculty_id):
    result = await query(
        "SELECT id, first_name, last_name, storage_folder FROM faculty WHERE id = $1",
        [faculty_id],
    )

    return result.rows[0] if result.rows else None


async def claim_storage_folder(faculty_id, folder):
    """Stores folder unless the person already has one or someone else holds it. Returns the stored folder or None."""
    result = await query(
        """UPDATE faculty
     SET storage_folder = COALESCE(storage_folder, $2)
     WHERE id = $1
       AND (
           storage_folder IS NOT NULL
           OR NOT EXISTS (
               SELECT 1 FROM faculty other WHERE LOWER(other.storage_folder) = LOWER($2)
           )
       )
     RETURNING storage_folder""",
        [faculty_id, folder],
    )

    return result.rows[0]["storage_folder"] if result.rows else None


async def is_storage_folder_taken(folder):
    result = await query(
        "SELECT EXISTS (SELECT 1 FROM faculty WHERE LOWER(storage_folder) = LOWER($1)) AS is_taken",
        [folder],
    )

    return bool(result.rows and result.rows[0]["is_taken"])
