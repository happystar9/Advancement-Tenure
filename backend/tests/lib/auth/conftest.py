from datetime import datetime, timezone

import pytest

from app.repositories.auth import session_repository
from app.repositories.auth.session_repository import ACTING_COLUMNS

STORE_FUNCTIONS = (
    "insert_session",
    "find_session",
    "delete_session",
    "delete_expired_sessions",
    "update_acting_columns",
    "save_tokens",
    "with_locked_session",
)


class FakeSessionStore:
    def __init__(self):
        self.rows = {}
        self.locked_row_override = None

    async def insert_session(self, row):
        self.rows[row["id_hash"]] = {**{column: None for column in ACTING_COLUMNS}, **row}

    async def find_session(self, id_hash):
        row = self._live_row(id_hash)

        return None if row is None else dict(row)

    async def delete_session(self, id_hash, client=None):
        return self.rows.pop(id_hash, None)

    async def delete_expired_sessions(self):
        now = datetime.now(timezone.utc)
        self.rows = {key: row for key, row in self.rows.items() if row["expires_at"] > now}

    async def update_acting_columns(self, id_hash, updates):
        row = self._live_row(id_hash)

        if row is None:
            return None

        for column in ACTING_COLUMNS:
            if column in updates:
                row[column] = updates[column]

        return dict(row)

    async def save_tokens(self, client, id_hash, values):
        self.rows[id_hash].update(values)

    async def with_locked_session(self, id_hash, callback):
        if self.locked_row_override is not None:
            self.rows[id_hash].update(self.locked_row_override)

        row = self._live_row(id_hash)

        return await callback(None, None if row is None else dict(row))

    def _live_row(self, id_hash):
        row = self.rows.get(id_hash)

        if row is None or row["expires_at"] <= datetime.now(timezone.utc):
            return None

        return row


@pytest.fixture(autouse=True)
def session_store(monkeypatch):
    store = FakeSessionStore()

    monkeypatch.setenv("OIDC_SESSION_SECRET", "test-session-secret")

    for name in STORE_FUNCTIONS:
        monkeypatch.setattr(session_repository, name, getattr(store, name))

    return store
