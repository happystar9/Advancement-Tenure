import os
import re
from contextlib import asynccontextmanager

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import AsyncConnectionPool

pool = None

PLACEHOLDER = re.compile(r"\$(\d+)")


class QueryResult:
    def __init__(self, rows, row_count):
        self.rows = rows
        self.rowCount = row_count


def adapt_sql(sql, params=None):
    values = list(params or [])
    ordered = []

    def replace(match):
        index = int(match.group(1)) - 1

        if index < 0 or index >= len(values):
            raise IndexError(f"Missing SQL parameter ${match.group(1)}")

        ordered.append(Jsonb(values[index]) if isinstance(values[index], dict) else values[index])
        return "%s"

    adapted = PLACEHOLDER.sub(replace, sql.replace("%", "%%"))

    return adapted, ordered


def _connection_kwargs():
    return {
        "host": os.environ.get("DB_HOST"),
        "port": int(os.environ.get("DB_PORT") or 5432),
        "dbname": os.environ.get("DB_NAME"),
        "user": os.environ.get("DB_USER"),
        "password": os.environ.get("DB_PASSWORD"),
        "row_factory": dict_row,
    }


async def init_pool():
    global pool

    if pool is not None:
        return pool

    pool = AsyncConnectionPool(
        kwargs=_connection_kwargs(),
        min_size=1,
        max_size=10,
        open=False,
    )
    await pool.open()

    return pool


async def close_pool():
    global pool

    if pool is not None:
        await pool.close()
        pool = None


async def _execute(connection, text, params):
    sql, ordered = adapt_sql(text, params)
    cursor = await connection.execute(sql, ordered)

    if cursor.description is None:
        return QueryResult([], cursor.rowcount)

    rows = await cursor.fetchall()

    return QueryResult(list(rows), cursor.rowcount)


async def query(text, params=None):
    active_pool = await init_pool()

    async with active_pool.connection() as connection:
        return await _execute(connection, text, params)


class TransactionClient:
    def __init__(self, connection):
        self.connection = connection

    async def query(self, text, params=None):
        return await _execute(self.connection, text, params)

    # A failed statement inside a savepoint undoes only the savepoint, so the transaction can go on.
    def savepoint(self):
        return self.connection.transaction()


async def with_transaction(callback):
    active_pool = await init_pool()

    async with active_pool.connection() as connection:
        async with connection.transaction():
            return await callback(TransactionClient(connection))


@asynccontextmanager
async def try_advisory_lock(key):
    """Yields True while this process holds the Postgres advisory lock `key`, or
    False when another session already holds it. The lock lives on one pooled
    connection and is released on exit, or by Postgres if that connection drops.
    """
    active_pool = await init_pool()

    async with active_pool.connection() as connection:
        result = await _execute(connection, "SELECT pg_try_advisory_lock($1) AS is_locked", [key])
        is_locked = result.rows[0]["is_locked"]

        try:
            yield is_locked
        finally:
            if is_locked:
                await _execute(connection, "SELECT pg_advisory_unlock($1)", [key])
