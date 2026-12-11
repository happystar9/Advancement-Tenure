import asyncio
import time
from datetime import datetime, timezone

import pytest

from app.errors import HttpError
from app.lib.auth import sessions
from app.lib.auth.sessions import (
    create_session,
    current_session,
    delete_session,
    get_session,
    hash_session_id,
    update_acting_context,
)

# Spaces never appear in the urlsafe base64 ciphertext, so a match can only mean the token leaked.
ACCESS_TOKEN = "plain access token"
REFRESH_TOKEN = "plain refresh token"
ID_TOKEN = "plain id token"


def run(coroutine):
    return asyncio.run(coroutine)


def start(expires_in=60, refresh_token=REFRESH_TOKEN):
    return run(create_session({
        "access_token": ACCESS_TOKEN,
        "expires_in": expires_in,
        "refresh_token": refresh_token,
        "id_token": ID_TOKEN,
    }, "subject-1"))


def expire_access_token(store, session_id):
    store.rows[hash_session_id(session_id)]["access_expires_at"] = datetime.fromtimestamp(time.time() - 1, tz=timezone.utc)


def stub_refresh(monkeypatch, tokens):
    calls = []

    def refresh(refresh_token):
        calls.append(refresh_token)

        if isinstance(tokens, Exception):
            raise tokens

        return tokens

    monkeypatch.setattr(sessions, "refresh_tokens", refresh)

    return calls


def test_tokens_are_stored_encrypted_under_a_hashed_id(session_store):
    session_id, _record = start()
    row = session_store.rows[hash_session_id(session_id)]

    assert session_id not in session_store.rows
    assert row["subject"] == "subject-1"

    for key, plain in (("access_token", ACCESS_TOKEN), ("refresh_token", REFRESH_TOKEN), ("id_token", ID_TOKEN)):
        assert row[key].startswith("v1.")
        assert plain not in row[key]

    record = run(get_session(session_id))
    assert record is not None
    assert record["access_token"] == ACCESS_TOKEN
    assert record["refresh_token"] == REFRESH_TOKEN


def test_unknown_session_is_none():
    assert run(get_session("missing")) is None
    assert run(current_session("missing")) is None


def test_rows_copied_between_sessions_cannot_be_read(session_store):
    first_id, _record = start()
    second_id, _record = start()
    first_hash = hash_session_id(first_id)
    second_hash = hash_session_id(second_id)

    session_store.rows[second_hash]["access_token"] = session_store.rows[first_hash]["access_token"]

    assert run(get_session(second_id)) is None
    assert second_hash not in session_store.rows


def test_a_changed_secret_signs_everyone_out(monkeypatch):
    session_id, _record = start()

    monkeypatch.setenv("OIDC_SESSION_SECRET", "rotated-secret")

    assert run(current_session(session_id)) is None


def test_refresh_rotates_tokens_and_keeps_the_acting_context(monkeypatch, session_store):
    session_id, _record = start()
    run(update_acting_context(session_id, {
        "active_role": "department_chair",
        "active_faculty_id": 12,
        "active_review_id": 7,
        "active_dossier_id": 3,
    }))
    expire_access_token(session_store, session_id)
    calls = stub_refresh(monkeypatch, {"access_token": "second", "expires_in": 300, "refresh_token": "refresh-2"})

    session = run(current_session(session_id))

    assert calls == [REFRESH_TOKEN]
    assert session is not None
    assert session["access_token"] == "second"
    assert session["active_role"] == "department_chair"
    assert session["active_review_id"] == 7
    stored = run(get_session(session_id))
    assert stored is not None
    assert stored["refresh_token"] == "refresh-2"
    assert stored["id_token"] == ID_TOKEN
    assert stored["active_dossier_id"] == 3


def test_fresh_session_does_not_refresh(monkeypatch):
    session_id, _record = start(expires_in=300)
    calls = stub_refresh(monkeypatch, AssertionError("should not refresh"))

    session = run(current_session(session_id))

    assert session is not None
    assert session["access_token"] == ACCESS_TOKEN
    assert calls == []


def test_refresh_is_skipped_when_another_request_already_refreshed(monkeypatch, session_store):
    session_id, _record = start()
    expire_access_token(session_store, session_id)
    session_store.locked_row_override = {
        "access_expires_at": datetime.fromtimestamp(time.time() + 300, tz=timezone.utc),
    }
    calls = stub_refresh(monkeypatch, AssertionError("should not refresh"))

    session = run(current_session(session_id))

    assert session is not None
    assert calls == []


def test_failed_refresh_deletes_the_session(monkeypatch, session_store):
    session_id, _record = start()
    expire_access_token(session_store, session_id)
    stub_refresh(monkeypatch, HttpError(401, "Sign-in could not be completed"))

    assert run(current_session(session_id)) is None
    assert session_store.rows == {}


def test_expired_access_without_refresh_token_signs_out(session_store):
    session_id, _record = start(refresh_token="")
    expire_access_token(session_store, session_id)

    assert run(current_session(session_id)) is None
    assert session_store.rows == {}


def test_expired_sessions_are_cleaned_up_on_login(session_store):
    old_id, _record = start()
    session_store.rows[hash_session_id(old_id)]["expires_at"] = datetime.fromtimestamp(time.time() - 1, tz=timezone.utc)

    start()

    assert hash_session_id(old_id) not in session_store.rows
    assert len(session_store.rows) == 1


def test_delete_returns_the_id_token_for_logout(session_store):
    session_id, _record = start()

    record = run(delete_session(session_id))

    assert record is not None
    assert record["id_token"] == ID_TOKEN
    assert session_store.rows == {}


def test_missing_access_token_is_rejected():
    with pytest.raises(HttpError):
        run(create_session({"expires_in": 60}))
