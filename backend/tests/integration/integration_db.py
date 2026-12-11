"""Builds a throwaway `facultyreview_test` database inside the compose Postgres from the
migrations, and runs each test inside a transaction that is rolled back afterward."""

import asyncio
import os
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.rows import DictRow, dict_row

from app import db

TEST_DB_NAME = "facultyreview_test"
LOCAL_DB_HOSTS = {"postgres", "localhost", "127.0.0.1"}
MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "db" / "migrations"


def _settings(dbname):
    return {
        "host": os.environ.get("DB_HOST"),
        "port": int(os.environ.get("DB_PORT") or 5432),
        "dbname": dbname,
        "user": os.environ.get("DB_USER"),
        "password": os.environ.get("DB_PASSWORD"),
    }


def skip_reason():
    """Why integration tests cannot run here, or None when they can."""
    host = os.environ.get("DB_HOST")

    if not host:
        return "DB_HOST is not set; run inside the compose backend container"

    if host not in LOCAL_DB_HOSTS:
        return "DB_HOST is not the local compose Postgres"

    try:
        with psycopg.connect(**_settings(os.environ.get("DB_NAME")), connect_timeout=3):
            return None
    except psycopg.OperationalError:
        return "the compose Postgres is not reachable"


def migration_up_sql(path):
    text = path.read_text(encoding="utf-8")
    up_part = text.split("-- migrate:up", 1)[1]

    return up_part.split("-- migrate:down", 1)[0]


def create_test_database():
    with psycopg.connect(**_settings(os.environ.get("DB_NAME")), autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB_NAME} WITH (FORCE)")
        admin.execute(f"CREATE DATABASE {TEST_DB_NAME}")

    with psycopg.connect(**_settings(TEST_DB_NAME)) as connection:
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            with connection.transaction():
                connection.execute(migration_up_sql(path).encode("utf-8"))


class SingleConnectionPool:
    """Stands in for the app pool: every query in a test shares one connection, so the
    app's own transactions become savepoints inside the test's transaction."""

    def __init__(self, connection):
        self._connection = connection

    @asynccontextmanager
    async def connection(self):
        yield self._connection


def current_client():
    """A transaction client on the running test's connection, for repository functions
    that take one."""
    if not isinstance(db.pool, SingleConnectionPool):
        raise RuntimeError("current_client() only works inside run(scenario)")

    return db.TransactionClient(db.pool._connection)


async def open_test_connection():
    return await psycopg.AsyncConnection[DictRow].connect(make_conninfo(**_settings(TEST_DB_NAME)), row_factory=dict_row)


async def _run_rolled_back(scenario):
    connection = await open_test_connection()
    db.pool = SingleConnectionPool(connection)

    try:
        await connection.execute("SELECT 1")
        return await scenario()
    finally:
        db.pool = None
        await connection.rollback()
        await connection.close()


def run_rolled_back(scenario):
    """Runs `await scenario()` against the test database and throws its writes away."""
    return asyncio.run(_run_rolled_back(scenario))
