import asyncio
import time
from types import SimpleNamespace

from app.lib.auth.cookies import LOGIN_COOKIE, sign_payload
from app.lib.auth.login_redirect import finish_login, start_login
from app.lib.auth.sessions import get_session

CONFIG = {
    "session_secret": "test-secret",
    "client_id": "client",
    "client_secret": "secret",
    "redirect_uri": "http://localhost:8021/api/auth/callback",
    "post_logout_redirect_uri": "http://localhost:8021/login",
    "scope": "openid profile email",
}


def request(cookies=None, query=None):
    return SimpleNamespace(cookies=cookies or {}, query_params=query or {})


def test_start_login_redirects_without_the_secret(monkeypatch):
    monkeypatch.setattr(
        "app.lib.auth.login_redirect.authorization_url",
        lambda state, verifier: "https://idp.example/auth?state=" + state,
    )
    monkeypatch.setattr(
        "app.lib.auth.login_redirect.signed_login_value",
        lambda state, verifier, expires_at: "signed-login",
    )
    response = start_login()
    location = response.headers["location"]
    set_cookie = " ".join(response.headers.getlist("set-cookie"))

    assert response.status_code == 302
    assert location.startswith("https://idp.example/auth?state=")
    assert "client_secret" not in location
    assert "at_login=signed-login" in set_cookie


def test_callback_rejects_a_mismatched_state(monkeypatch):
    monkeypatch.setattr("app.lib.auth.login_redirect.load_oidc_config", lambda: CONFIG)
    monkeypatch.setattr(
        "app.lib.auth.login_redirect.exchange_code",
        lambda code, verifier: (_ for _ in ()).throw(AssertionError("should not exchange")),
    )
    value = sign_payload(
        {"state": "good", "verifier": "verifier", "exp": time.time() + 60},
        CONFIG["session_secret"],
    )
    response = asyncio.run(finish_login(request({LOGIN_COOKIE: value}, {"code": "code-1", "state": "bad"})))

    assert response.status_code == 302
    assert response.headers["location"].startswith("/login?error=")


def test_callback_stores_a_session_cookie(monkeypatch):
    monkeypatch.setattr("app.lib.auth.login_redirect.load_oidc_config", lambda: CONFIG)
    monkeypatch.setattr(
        "app.lib.auth.login_redirect.exchange_code",
        lambda code, verifier: {
            "access_token": "access",
            "refresh_token": "refresh",
            "id_token": "id",
            "expires_in": 100,
            "refresh_expires_in": 200,
        },
    )
    monkeypatch.setattr(
        "app.lib.auth.login_redirect.validate_access_token",
        lambda token: {"email": "ada@college.edu"},
    )
    value = sign_payload(
        {"state": "good", "verifier": "verifier", "exp": time.time() + 60},
        CONFIG["session_secret"],
    )
    response = asyncio.run(finish_login(request({LOGIN_COOKIE: value}, {"code": "code-1", "state": "good"})))
    set_cookie = " ".join(response.headers.getlist("set-cookie"))

    assert response.status_code == 302
    assert response.headers["location"] == "/login"
    assert "at_session=" in set_cookie

    session_id = set_cookie.split("at_session=", 1)[1].split(";", 1)[0]
    record = asyncio.run(get_session(session_id))
    assert record is not None
    assert record["refresh_token"] == "refresh"
