from app.db import query, with_transaction


ACTING_COLUMNS = (
    "active_role",
    "active_faculty_id",
    "active_staff_id",
    "active_review_id",
    "active_dossier_id",
)


async def insert_session(row):
    await query(
        """INSERT INTO auth_session (
               id_hash, subject, access_token, refresh_token, id_token, access_expires_at, expires_at
           ) VALUES ($1, $2, $3, $4, $5, $6, $7)""",
        [
            row["id_hash"],
            row["subject"],
            row["access_token"],
            row["refresh_token"],
            row["id_token"],
            row["access_expires_at"],
            row["expires_at"],
        ],
    )


async def find_session(id_hash):
    result = await query(
        "SELECT * FROM auth_session WHERE id_hash = $1 AND expires_at > NOW()",
        [id_hash],
    )

    return result.rows[0] if result.rows else None


async def delete_session(id_hash, client=None):
    run = client.query if client is not None else query
    result = await run("DELETE FROM auth_session WHERE id_hash = $1 RETURNING *", [id_hash])

    return result.rows[0] if result.rows else None


async def delete_expired_sessions():
    await query("DELETE FROM auth_session WHERE expires_at <= NOW()")


async def update_acting_columns(id_hash, updates):
    columns = [column for column in ACTING_COLUMNS if column in updates]

    if not columns:
        return await find_session(id_hash)

    assignments = ", ".join(f"{column} = ${index + 2}" for index, column in enumerate(columns))
    result = await query(
        f"""UPDATE auth_session SET {assignments}
            WHERE id_hash = $1 AND expires_at > NOW() RETURNING *""",
        [id_hash, *[updates[column] for column in columns]],
    )

    return result.rows[0] if result.rows else None


async def save_tokens(client, id_hash, row):
    await client.query(
        """UPDATE auth_session SET access_token = $2, refresh_token = $3, id_token = $4,
               access_expires_at = $5
           WHERE id_hash = $1""",
        [
            id_hash,
            row["access_token"],
            row["refresh_token"],
            row["id_token"],
            row["access_expires_at"],
        ],
    )


async def with_locked_session(id_hash, callback):
    async def work(client):
        result = await client.query(
            "SELECT * FROM auth_session WHERE id_hash = $1 AND expires_at > NOW() FOR UPDATE",
            [id_hash],
        )

        return await callback(client, result.rows[0] if result.rows else None)

    return await with_transaction(work)
