import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from starlette.requests import Request

from app.errors import HttpError
from app.lib.auth import middleware as middleware_mod
from app.lib.auth.middleware import oidc_middleware, should_protect


class FakeRequest:
    def __init__(self, path, cookies=None):
        self.scope = {"path": path}
        self.cookies = cookies or {}
        self.state = SimpleNamespace()


async def ok_next(request):
    return SimpleNamespace(status_code=200, body=getattr(request.state, "identity", None))


def test_api_paths_are_protected():
    assert should_protect("/api/auth/me") is True
    assert should_protect("/api/auth/login") is False
    assert should_protect("/api/auth/callback") is False
    assert should_protect("/api/auth/logout") is False
    assert should_protect("/") is False


def test_api_without_cookie_is_unauthorized():
    response = asyncio.run(oidc_middleware(FakeRequest("/api/auth/me"), ok_next))

    assert response.status_code == 401


def host_header_request(path, host):
    scope = {
        "type": "http",
        "method": "GET",
        "scheme": "http",
        "server": ("backend", 3000),
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", host.encode())],
    }

    return Request(scope)


def test_crafted_host_header_does_not_skip_login():
    request = host_header_request("/api/faculty", "x?")
    response = asyncio.run(oidc_middleware(request, ok_next))

    assert request.url.path != "/api/faculty"
    assert response.status_code == 401


def test_login_stays_public():
    response = asyncio.run(oidc_middleware(FakeRequest("/api/auth/login"), ok_next))

    assert response.status_code == 200


def test_invalid_session_is_unauthorized(monkeypatch):
    monkeypatch.setattr(middleware_mod, "current_session", AsyncMock(return_value=None))
    request = FakeRequest("/api/auth/me", {"at_session": "missing"})
    response = asyncio.run(oidc_middleware(request, ok_next))

    assert response.status_code == 401


def test_unprovisioned_account_is_forbidden(monkeypatch):
    monkeypatch.setattr(middleware_mod, "current_session", AsyncMock(return_value={"access_token": "good-token"}))
    monkeypatch.setattr(middleware_mod, "validate_access_token", lambda token: {"email": "none@college.edu"})
    monkeypatch.setattr(
        middleware_mod,
        "identity_from_claims",
        AsyncMock(side_effect=HttpError(403, "Your account is not provisioned")),
    )
    request = FakeRequest("/api/auth/me", {"at_session": "abc"})
    response = asyncio.run(oidc_middleware(request, ok_next))

    assert response.status_code == 403


def test_valid_session_sets_identity(monkeypatch):
    identity = {
        "email": "ada@college.edu",
        "facultyId": 12,
        "allowedRoles": ["faculty_member"],
    }
    monkeypatch.setattr(middleware_mod, "current_session", AsyncMock(return_value={"access_token": "good-token"}))
    monkeypatch.setattr(middleware_mod, "validate_access_token", lambda token: {"email": "ada@college.edu"})
    monkeypatch.setattr(middleware_mod, "identity_from_claims", AsyncMock(return_value=identity))
    request = FakeRequest("/api/auth/me", {"at_session": "abc"})
    response = asyncio.run(oidc_middleware(request, ok_next))

    assert response.status_code == 200
    assert request.state.identity["facultyId"] == 12
    assert isinstance(response, SimpleNamespace)
    assert response.body["facultyId"] == 12
