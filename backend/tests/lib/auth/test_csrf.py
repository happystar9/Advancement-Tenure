import asyncio
from types import SimpleNamespace

import pytest

from app.lib.auth.csrf import app_origin, csrf_middleware, is_allowed_request

APP_URL = "https://reviews.example.edu"
GOOD_HEADER = {"x-requested-with": "facultyreviews"}


@pytest.fixture(autouse=True)
def redirect_uri(monkeypatch):
    monkeypatch.setenv("OIDC_REDIRECT_URI", f"{APP_URL}/api/auth/callback")


class FakeRequest:
    def __init__(self, method, path, headers=None):
        self.method = method
        self.scope = {"path": path}
        self.headers = headers or {}


async def ok_next(_request):
    return SimpleNamespace(status_code=200)


def run(method, path, headers=None):
    return asyncio.run(csrf_middleware(FakeRequest(method, path, headers), ok_next))


def test_app_origin_comes_from_redirect_uri():
    assert app_origin() == APP_URL


def test_app_origin_is_empty_without_redirect_uri(monkeypatch):
    monkeypatch.delenv("OIDC_REDIRECT_URI", raising=False)

    assert app_origin() == ""


def test_post_without_header_is_blocked():
    response = run("POST", "/api/reviews")

    assert response.status_code == 403


def test_post_with_wrong_header_value_is_blocked():
    response = run("POST", "/api/reviews", {"x-requested-with": "XMLHttpRequest"})

    assert response.status_code == 403


def test_post_with_header_is_allowed():
    response = run("POST", "/api/reviews", GOOD_HEADER)

    assert response.status_code == 200


def test_post_with_own_origin_is_allowed():
    response = run("POST", "/api/reviews", {**GOOD_HEADER, "origin": APP_URL})

    assert response.status_code == 200


def test_post_with_foreign_origin_is_blocked():
    response = run("POST", "/api/reviews", {**GOOD_HEADER, "origin": "https://other.example.edu"})

    assert response.status_code == 403


def test_origin_is_blocked_when_app_origin_is_unknown(monkeypatch):
    monkeypatch.delenv("OIDC_REDIRECT_URI", raising=False)

    response = run("POST", "/api/reviews", {**GOOD_HEADER, "origin": APP_URL})

    assert response.status_code == 403


@pytest.mark.parametrize("method", ["PUT", "PATCH", "DELETE"])
def test_other_unsafe_methods_need_header(method):
    assert is_allowed_request(method, "/api/reviews", {}) is False
    assert is_allowed_request(method, "/api/reviews", GOOD_HEADER) is True


@pytest.mark.parametrize("method", ["GET", "HEAD", "OPTIONS"])
def test_safe_methods_skip_check(method):
    assert is_allowed_request(method, "/api/reviews", {}) is True


def test_oidc_callback_get_skips_check():
    assert is_allowed_request("GET", "/api/auth/callback", {"origin": "https://login.example.com"}) is True


def test_non_api_paths_skip_check():
    assert is_allowed_request("POST", "/", {}) is True
