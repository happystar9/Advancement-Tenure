import time

from app.lib.auth.config import cookie_secure
from app.lib.auth.cookies import read_payload, sign_payload


def test_signed_payload_round_trip():
    payload = {"state": "abc", "verifier": "ver", "exp": time.time() + 60}
    value = sign_payload(payload, "secret")

    read = read_payload(value, "secret")
    assert read is not None
    assert read["state"] == "abc"


def test_tampered_payload_is_rejected():
    value = sign_payload({"state": "abc", "exp": time.time() + 60}, "secret")

    assert read_payload(value + "x", "secret") is None
    assert read_payload(value, "other") is None


def test_expired_payload_is_rejected():
    value = sign_payload({"state": "abc", "exp": time.time() - 5}, "secret")

    assert read_payload(value, "secret") is None


def test_cookie_is_secure_for_https_redirect(monkeypatch):
    monkeypatch.setenv("OIDC_REDIRECT_URI", "https://example.edu/api/auth/callback")

    assert cookie_secure() is True


def test_cookie_is_not_secure_for_localhost_redirect(monkeypatch):
    monkeypatch.setenv("OIDC_REDIRECT_URI", "http://localhost:5173/api/auth/callback")

    assert cookie_secure() is False


def test_cookie_is_not_secure_for_loopback_redirect(monkeypatch):
    monkeypatch.setenv("OIDC_REDIRECT_URI", "http://127.0.0.1:5173/api/auth/callback")

    assert cookie_secure() is False


def test_cookie_is_secure_for_non_local_http_redirect(monkeypatch):
    monkeypatch.setenv("OIDC_REDIRECT_URI", "http://example.edu/api/auth/callback")

    assert cookie_secure() is True


def test_cookie_is_secure_without_redirect(monkeypatch):
    monkeypatch.delenv("OIDC_REDIRECT_URI", raising=False)

    assert cookie_secure() is True
