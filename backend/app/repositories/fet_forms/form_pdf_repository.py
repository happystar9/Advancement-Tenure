from app.db import query

OBSERVATION_PDF = "observation"
COMPREHENSIVE_PDF = "comprehensive"
SYNOPSIS_PDF = "synopsis"

# Fixed table and column names per form; never built from request input.
_COLUMNS = {
    OBSERVATION_PDF: ("course_observation", "pdf_path", "pdf_hash"),
    COMPREHENSIVE_PDF: ("comprehensive_review", "pdf_path", "pdf_hash"),
    SYNOPSIS_PDF: ("review", "at_synopsis_pdf_path", "at_synopsis_pdf_hash"),
}


async def find_pdf_state(target, row_id):
    table, path_column, hash_column = _COLUMNS[target]
    result = await query(
        f"SELECT {path_column} AS path, {hash_column} AS hash FROM {table} WHERE id = $1",
        [row_id],
    )
    row = result.rows[0] if result.rows else {}

    return {"path": row.get("path"), "hash": row.get("hash")}


async def claim_pdf_path(target, row_id, path, digest):
    table, path_column, hash_column = _COLUMNS[target]
    result = await query(
        f"""UPDATE {table}
     SET {path_column} = $2, {hash_column} = $3
     WHERE id = $1 AND {path_column} IS NULL
     RETURNING id""",
        [row_id, path, digest],
    )

    return bool(result.rows)


async def save_pdf_hash(target, row_id, path, digest):
    table, path_column, hash_column = _COLUMNS[target]

    await query(
        f"UPDATE {table} SET {hash_column} = $3 WHERE id = $1 AND {path_column} = $2",
        [row_id, path, digest],
    )


async def clear_pdf_state(target, row_id, path):
    table, path_column, hash_column = _COLUMNS[target]
    result = await query(
        f"""UPDATE {table}
     SET {path_column} = NULL, {hash_column} = NULL
     WHERE id = $1 AND {path_column} = $2
     RETURNING id""",
        [row_id, path],
    )

    return bool(result.rows)
