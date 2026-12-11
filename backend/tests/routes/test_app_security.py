import asyncio

import pytest
from fastapi.responses import Response

from app.main import API_CONTENT_SECURITY_POLICY, app, create_app

EXPECTED_API_HEADERS = {
    "x-content-type-options": "nosniff",
    "cache-control": "no-store",
    "content-security-policy": API_CONTENT_SECURITY_POLICY,
    "cross-origin-resource-policy": "same-origin",
    "referrer-policy": "strict-origin-when-cross-origin",
    "x-frame-options": "SAMEORIGIN",
}


def call_app(path, host="backend", application=app):
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "server": ("backend", 3000),
        "client": ("127.0.0.1", 50000),
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", host.encode())],
    }
    messages = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        messages.append(message)

    asyncio.run(application(scope, receive, send))
    start = next(message for message in messages if message["type"] == "http.response.start")
    headers = {name.decode().lower(): value.decode() for name, value in start["headers"]}

    return start["status"], headers


def test_crafted_host_header_cannot_reach_protected_route():
    status, _headers = call_app("/api/faculty", host="x?")

    assert status == 401


def test_api_responses_send_nosniff():
    status, headers = call_app("/api/faculty")

    assert status == 401
    assert headers["x-content-type-options"] == "nosniff"


def test_public_responses_send_nosniff():
    status, headers = call_app("/")

    assert status == 200
    assert headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize(("path", "expected_status"), [("/api/faculty", 401), ("/", 200), ("/api/missing", 401)])
def test_every_response_sends_the_api_security_headers(path, expected_status):
    status, headers = call_app(path)

    assert status == expected_status

    for name, value in EXPECTED_API_HEADERS.items():
        assert headers[name] == value


def test_api_responses_are_never_stored():
    _status, headers = call_app("/api/faculty")

    assert headers["cache-control"] == "no-store"


def test_headers_a_handler_sets_are_kept():
    application = create_app()

    @application.get("/own-headers")
    async def own_headers():
        return Response(
            b"photo",
            headers={"Cache-Control": "private, max-age=86400", "Content-Security-Policy": "sandbox"},
        )

    status, headers = call_app("/own-headers", application=application)

    assert status == 200
    assert headers["cache-control"] == "private, max-age=86400"
    assert headers["content-security-policy"] == "sandbox"
    assert headers["cross-origin-resource-policy"] == "same-origin"
