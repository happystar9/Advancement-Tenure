import base64
import hashlib
import hmac
import json
import time

from app.lib.auth.config import cookie_secure

LOGIN_COOKIE = "at_login"
SESSION_COOKIE = "at_session"
LOGIN_MAX_AGE = 600


def _cookie_kwargs():
    return {
        "httponly": True,
        "samesite": "lax",
        "secure": cookie_secure(),
        "path": "/",
    }


def _encode(raw):
    return base64.urlsafe_b64encode(raw).decode("utf-8").rstrip("=")


def _decode(text):
    padded = text + ("=" * (-len(text) % 4))

    return base64.urlsafe_b64decode(padded.encode("utf-8"))


def sign_payload(payload, secret):
    body = _encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(secret.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).digest()

    return body + "." + _encode(signature)


def read_payload(value, secret):
    if not isinstance(value, str) or "." not in value or not secret:
        return None

    body, signature = value.split(".", 1)
    expected = _encode(hmac.new(secret.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).digest())

    if not hmac.compare_digest(expected, signature):
        return None

    try:
        payload = json.loads(_decode(body).decode("utf-8"))
    except (json.JSONDecodeError, ValueError, UnicodeError):
        return None

    if not isinstance(payload, dict):
        return None

    try:
        expires_at = float(payload.get("exp") or 0)
    except (TypeError, ValueError):
        return None

    if expires_at < time.time():
        return None

    return payload


def set_login_cookie(response, value):
    response.set_cookie(LOGIN_COOKIE, value, max_age=LOGIN_MAX_AGE, **_cookie_kwargs())


def set_session_cookie(response, session_id, max_age):
    response.set_cookie(SESSION_COOKIE, session_id, max_age=int(max_age), **_cookie_kwargs())


def clear_login_cookie(response):
    response.delete_cookie(LOGIN_COOKIE, **_cookie_kwargs())


def clear_auth_cookies(response):
    flags = _cookie_kwargs()

    response.delete_cookie(LOGIN_COOKIE, **flags)
    response.delete_cookie(SESSION_COOKIE, **flags)
