import asyncio
import hashlib
import os
import secrets
import time
from datetime import datetime, timezone

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.errors import HttpError
from app.lib.auth.config import OidcConfigError
from app.lib.auth.cookies import _decode, _encode
from app.lib.auth.oidc import refresh_tokens
from app.repositories.auth import session_repository

TOKEN_KEYS = ("access_token", "refresh_token", "id_token")
REFRESH_MARGIN_SECONDS = 30


def token_record(tokens, previous=None):
    access_token = tokens.get("access_token") if isinstance(tokens, dict) else None

    if not isinstance(access_token, str) or not access_token:
        raise HttpError(401, "Sign-in could not be completed")

    previous = previous or {}
    expires_in = _positive_int(tokens.get("expires_in"), 300)
    refresh_for = _positive_int(tokens.get("refresh_expires_in"), expires_in)
    refresh_token = tokens.get("refresh_token") or previous.get("refresh_token") or ""
    id_token = tokens.get("id_token") or previous.get("id_token") or ""

    return {
        "access_token": access_token,
        "refresh_token": refresh_token if isinstance(refresh_token, str) else "",
        "id_token": id_token if isinstance(id_token, str) else "",
        "access_expires_at": time.time() + expires_in,
        "cookie_max_age": max(refresh_for, 60),
    }


async def create_session(tokens, subject=None):
    session_id = secrets.token_urlsafe(32)
    id_hash = hash_session_id(session_id)
    record = token_record(tokens)
    row = {
        **_encrypted_tokens(id_hash, record),
        "id_hash": id_hash,
        "subject": subject if isinstance(subject, str) and subject else None,
        "expires_at": _timestamp(time.time() + record["cookie_max_age"]),
    }

    await session_repository.delete_expired_sessions()
    await session_repository.insert_session(row)

    return session_id, record


async def get_session(session_id):
    if not session_id:
        return None

    id_hash = hash_session_id(session_id)
    row = await session_repository.find_session(id_hash)

    return await _readable_record(id_hash, row)


async def delete_session(session_id):
    if not session_id:
        return None

    id_hash = hash_session_id(session_id)
    row = await session_repository.delete_session(id_hash)

    try:
        return None if row is None else _to_record(id_hash, row)
    except SessionCryptoError:
        return None


async def update_acting_context(session_id, updates):
    if not session_id:
        return None

    id_hash = hash_session_id(session_id)
    row = await session_repository.update_acting_columns(id_hash, updates)

    return await _readable_record(id_hash, row)


async def current_session(session_id):
    session = await get_session(session_id)

    if session is None or _is_fresh(session):
        return session

    return await _refresh_session(session_id)


async def _refresh_session(session_id):
    id_hash = hash_session_id(session_id)

    async def refresh(client, row):
        if row is None:
            return None

        try:
            session = _to_record(id_hash, row)
        except SessionCryptoError:
            await session_repository.delete_session(id_hash, client)

            return None

        if _is_fresh(session):
            return session

        try:
            record = await _refreshed_tokens(session)
        except HttpError:
            await session_repository.delete_session(id_hash, client)

            return None

        await session_repository.save_tokens(client, id_hash, _encrypted_tokens(id_hash, record))
        session.update({key: record[key] for key in (*TOKEN_KEYS, "access_expires_at")})

        return session

    return await session_repository.with_locked_session(id_hash, refresh)


async def _refreshed_tokens(session):
    if not session.get("refresh_token"):
        raise HttpError(401, "Authentication required")

    tokens = await asyncio.to_thread(refresh_tokens, session["refresh_token"])

    return token_record(tokens, session)


async def _readable_record(id_hash, row):
    if row is None:
        return None

    try:
        return _to_record(id_hash, row)
    except SessionCryptoError:
        await session_repository.delete_session(id_hash)

        return None


def _to_record(id_hash, row):
    record = {key: decrypt_token(row.get(key) or "", id_hash) for key in TOKEN_KEYS}
    record["access_expires_at"] = row["access_expires_at"].timestamp()

    for key in session_repository.ACTING_COLUMNS:
        if row.get(key) is not None:
            record[key] = row[key]

    return record


def _encrypted_tokens(id_hash, record):
    return {
        "access_token": encrypt_token(record["access_token"], id_hash),
        "refresh_token": encrypt_token(record["refresh_token"], id_hash),
        "id_token": encrypt_token(record["id_token"], id_hash),
        "access_expires_at": _timestamp(record["access_expires_at"]),
    }


def _is_fresh(session):
    return session["access_expires_at"] > time.time() + REFRESH_MARGIN_SECONDS


def _timestamp(epoch_seconds):
    return datetime.fromtimestamp(epoch_seconds, tz=timezone.utc)


def _positive_int(value, fallback):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return fallback

    if number < 1:
        return fallback

    return number


KEY_VERSION = "v1"
KEY_INFO = b"at-session-tokens-v1"
NONCE_BYTES = 12


class SessionCryptoError(RuntimeError):
    pass


def hash_session_id(session_id):
    return hashlib.sha256(session_id.encode("utf-8")).hexdigest()


def _session_key():
    secret = os.environ.get("OIDC_SESSION_SECRET", "").strip()

    if not secret:
        raise OidcConfigError("OIDC configuration is not set")

    hkdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=KEY_INFO)

    return hkdf.derive(secret.encode("utf-8"))


def encrypt_token(token, id_hash):
    if not token:
        return ""

    nonce = os.urandom(NONCE_BYTES)
    sealed = AESGCM(_session_key()).encrypt(nonce, token.encode("utf-8"), id_hash.encode("utf-8"))

    return KEY_VERSION + "." + _encode(nonce + sealed)


def decrypt_token(value, id_hash):
    if not value:
        return ""

    version, _, body = value.partition(".")

    if version != KEY_VERSION or not body:
        raise SessionCryptoError("Unknown session token format")

    try:
        raw = _decode(body)
        plain = AESGCM(_session_key()).decrypt(raw[:NONCE_BYTES], raw[NONCE_BYTES:], id_hash.encode("utf-8"))
    except (InvalidTag, ValueError) as error:
        raise SessionCryptoError("Session token could not be decrypted") from error

    return plain.decode("utf-8")


