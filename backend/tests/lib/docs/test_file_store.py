import asyncio
import io
import json
import threading
from http.client import HTTPMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.error import HTTPError
from urllib.parse import parse_qs, quote, unquote, urlparse
from urllib.request import Request

import pytest

from app.lib.docs import graph_client, graph_transport
from app.lib.docs.file_store import delete_file, list_files, read_file, save_file
from app.lib.docs.graph_client import clear_cache
from app.lib.docs.graph_error import GraphError, raise_graph

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"
TOKEN_URL = "https://login.microsoftonline.com/tenant-id/oauth2/v2.0/token"
SITE_URL = f"{GRAPH_ROOT}/sites/snow0.sharepoint.com:/sites/advancement-tenure-dev"
DRIVE_URL = f"{GRAPH_ROOT}/sites/site-1/drive"
FOLDER_ROOT = f"{GRAPH_ROOT}/drives/drive-1/root:/app-files"
UPLOAD_URL = "https://upload.example/session"
NEXT_URL = "https://graph.example/next"
STORAGE_FOLDER = "Jane Doe/Dossiers"


def _header(request, name):
    for key, value in request.header_items():
        if key.lower() == name.lower():
            return value

    return None


class _Headers(dict):
    def get(self, key, default=None):
        if key in self:
            return self[key]

        return super().get(str(key).lower(), default)


def _encoded(path):
    return "/".join(quote(part, safe="") for part in path.split("/"))


def _storage_path(url, suffix):
    if not url.startswith(f"{FOLDER_ROOT}/") or not url.endswith(suffix):
        return None

    raw = url.removeprefix(f"{FOLDER_ROOT}/").removesuffix(suffix)

    return unquote(raw.split("?", 1)[0])


def _children_prefix(url):
    base = url.split("?", 1)[0]

    if base == f"{FOLDER_ROOT}:/children":
        return ""

    if base.startswith(NEXT_URL):
        prefix = parse_qs(urlparse(url).query).get("prefix", [""])[0]

        return unquote(prefix)

    path = _storage_path(base, ":/children")

    return path


def _child_entries(stored, prefix):
    entries = {}

    for key in stored:
        if key == UPLOAD_URL:
            continue

        if prefix:
            if not str(key).startswith(f"{prefix}/"):
                continue

            rest = key[len(prefix) + 1:]
        else:
            rest = key

        if not rest:
            continue

        head, separator, _tail = rest.partition("/")
        entries[head] = "folder" if separator else "file"

    return entries


def _children_payload(stored, url):
    prefix = _children_prefix(url)

    if prefix is None:
        return None

    entries = _child_entries(stored, prefix)
    names = sorted(entries)
    page_two = "page=2" in url

    if page_two:
        page = names[1:]
        next_link = None
    elif len(names) > 1:
        page = names[:1]
        next_link = f"{NEXT_URL}?prefix={quote(prefix, safe='')}&page=2"
    else:
        page = names
        next_link = None

    value = [
        {"name": name, entries[name]: {}}
        for name in page
        if name in entries
    ]

    if page_two:
        value.append({"name": "nested", "folder": {}})

    payload: dict[str, Any] = {"value": value}

    if next_link:
        payload["@odata.nextLink"] = next_link

    return payload


def _fake_send(stored, calls):
    def fake_send(request, follow_redirect):
        url = request.full_url
        method = request.get_method().upper()
        calls.append({
            "url": url,
            "method": method,
            "auth": _header(request, "Authorization"),
            "range": _header(request, "Content-Range"),
            "data": bytes(request.data or b""),
            "follow_redirect": follow_redirect,
        })

        if url == TOKEN_URL and method == "POST":
            body = json.dumps({"access_token": "token-1", "expires_in": 3600}).encode()

            return 200, _Headers(), body

        if url == SITE_URL and method == "GET":
            return 200, _Headers(), json.dumps({"id": "site-1"}).encode()

        if url == DRIVE_URL and method == "GET":
            return 200, _Headers(), json.dumps({"id": "drive-1"}).encode()

        if method == "PUT" and (filename := _storage_path(url, ":/content")):
            stored[filename] = bytes(request.data or b"")

            return 201, _Headers(), b""

        if method == "POST" and url.endswith(":/createUploadSession"):
            return 200, _Headers(), json.dumps({"uploadUrl": UPLOAD_URL}).encode()

        if method == "POST" and ":/children" in url:
            return 201, _Headers(), json.dumps({"id": "folder-1"}).encode()

        if url == UPLOAD_URL and method == "PUT":
            content_range = _header(request, "Content-Range") or ""
            start = int(content_range.split(" ")[1].split("-")[0])
            total = int(content_range.rsplit("/", 1)[-1])
            chunk = bytes(request.data or b"")
            stored[UPLOAD_URL] = stored.get(UPLOAD_URL, b"")[:start] + chunk
            status = 201 if start + len(chunk) >= total else 202

            return status, _Headers(), b""

        if method == "GET" and (filename := _storage_path(url, ":/content")):
            if filename not in stored:
                return 404, _Headers(), b""

            location = f"https://download.example/{_encoded(filename)}"

            return 302, _Headers({"Location": location}), b""

        if method == "GET" and url.startswith("https://download.example/"):
            filename = unquote(url.removeprefix("https://download.example/"))

            return 200, _Headers(), stored[filename]

        if method == "DELETE" and (filename := _storage_path(url, "")):
            if filename not in stored:
                return 404, _Headers(), b""

            del stored[filename]

            return 204, _Headers(), b""

        if method == "GET" and (":/children" in url or url.startswith(NEXT_URL)):
            payload = _children_payload(stored, url)

            if payload is None:
                return 404, _Headers(), b""

            return 200, _Headers(), json.dumps(payload).encode()

        if method == "GET" and (filename := _storage_path(url, "")):
            if filename not in stored:
                return 404, _Headers(), b""

            return 200, _Headers(), json.dumps({"id": "item-1"}).encode()

        return 404, _Headers(), b""

    return fake_send


@pytest.fixture
def sharepoint_mock(monkeypatch):
    for key, value in {
        "AZURE_TENANT_ID": "tenant-id",
        "AZURE_CLIENT_ID": "client-id",
        "AZURE_CLIENT_SECRET": "client-secret",
        "SHAREPOINT_HOSTNAME": "snow0.sharepoint.com",
        "SHAREPOINT_SITE_PATH": "/sites/advancement-tenure-dev",
    }.items():
        monkeypatch.setenv(key, value)

    clear_cache()
    stored = {}
    calls = []
    monkeypatch.setattr(graph_client, "_send", _fake_send(stored, calls))

    return stored, calls


def test_save_file_writes_the_correct_bytes_and_returns_a_filename_string(sharepoint_mock):
    stored, calls = sharepoint_mock
    payload = b"hello-store"
    filename = asyncio.run(save_file(payload, "note.txt", STORAGE_FOLDER))
    put = [call for call in calls if call["method"] == "PUT"][-1]
    token_call = next(call for call in calls if call["url"] == TOKEN_URL)

    assert filename == f"{STORAGE_FOLDER}/note.txt"
    assert stored[filename] == payload
    assert put["url"] == f"{FOLDER_ROOT}/{_encoded(filename)}:/content"
    assert put["auth"] == "Bearer token-1"
    assert b"grant_type=client_credentials" in token_call["data"]
    assert b"client_secret=client-secret" in token_call["data"]
    assert token_call["auth"] is None


def test_read_file_returns_a_buffer_equal_to_what_was_saved(sharepoint_mock):
    _stored, calls = sharepoint_mock
    payload = bytes([0x00, 0x01, 0xFE, 0xFF])
    filename = asyncio.run(save_file(payload, "payload.bin", STORAGE_FOLDER))
    loaded = asyncio.run(read_file(filename))
    download = next(
        call for call in calls if call["url"] == f"https://download.example/{_encoded(filename)}"
    )

    assert isinstance(loaded, (bytes, bytearray))
    assert loaded == payload
    assert download["auth"] is None
    assert download["follow_redirect"] is True


def test_two_save_file_calls_with_the_same_original_name_produce_different_filenames(sharepoint_mock):
    payload = b"same-name"
    first = asyncio.run(save_file(payload, "report.pdf", STORAGE_FOLDER))
    second = asyncio.run(save_file(payload, "report.pdf", STORAGE_FOLDER))

    assert first == f"{STORAGE_FOLDER}/report.pdf"
    assert second == f"{STORAGE_FOLDER}/report (2).pdf"


def test_read_file_with_a_nonexistent_path_rejects_with_an_error(sharepoint_mock):
    with pytest.raises(OSError, match="File not found"):
        asyncio.run(read_file("missing-file.txt"))


def test_list_files_returns_filenames_stored_on_sharepoint(sharepoint_mock):
    first = asyncio.run(save_file(b"a", "a.txt", STORAGE_FOLDER))
    second = asyncio.run(save_file(b"b", "b.txt", STORAGE_FOLDER))
    files = asyncio.run(list_files())

    assert sorted(files) == sorted([first, second])


def test_delete_file_removes_the_stored_file(sharepoint_mock):
    stored, calls = sharepoint_mock
    filename = asyncio.run(save_file(b"gone", "gone.txt", STORAGE_FOLDER))
    asyncio.run(delete_file(filename))
    deleted = [call for call in calls if call["method"] == "DELETE"][-1]

    assert deleted["url"] == f"{FOLDER_ROOT}/{_encoded(filename)}"
    assert filename not in stored

    with pytest.raises(OSError, match="File not found"):
        asyncio.run(read_file(filename))

    asyncio.run(delete_file("missing-file.txt"))


def test_large_file_uses_an_upload_session(sharepoint_mock, monkeypatch):
    stored, calls = sharepoint_mock
    monkeypatch.setattr(graph_client, "SIMPLE_UPLOAD_LIMIT", 3)
    monkeypatch.setattr(graph_client, "UPLOAD_CHUNK_BYTES", 3)
    filename = asyncio.run(save_file(b"abcde", "big.txt", STORAGE_FOLDER))
    ranges = [call["range"] for call in calls if call["url"] == UPLOAD_URL]

    assert stored[UPLOAD_URL] == b"abcde"
    assert ranges == ["bytes 0-2/5", "bytes 3-4/5"]
    assert all(call["auth"] is None for call in calls if call["url"] == UPLOAD_URL)
    session = f"{FOLDER_ROOT}/{_encoded(filename)}:/createUploadSession"
    assert any(call["url"] == session for call in calls)


def test_save_file_rejects_a_file_over_the_size_limit(sharepoint_mock, monkeypatch):
    _stored, calls = sharepoint_mock
    monkeypatch.setattr("app.lib.docs.file_store.MAX_UPLOAD_BYTES", 4)

    with pytest.raises(OSError, match="Could not save file"):
        asyncio.run(save_file(b"12345", "too-big.txt", STORAGE_FOLDER))

    assert calls == []


def test_sharepoint_configuration_is_required(monkeypatch):
    for key in (
        "AZURE_TENANT_ID",
        "AZURE_CLIENT_ID",
        "AZURE_CLIENT_SECRET",
        "SHAREPOINT_HOSTNAME",
        "SHAREPOINT_SITE_PATH",
    ):
        monkeypatch.delenv(key, raising=False)

    clear_cache()

    with pytest.raises(RuntimeError, match="SharePoint configuration is not set"):
        asyncio.run(save_file(b"x", "note.txt", STORAGE_FOLDER))


def test_send_returns_a_redirect_without_following_it():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", "https://download.example/secret")
            self.end_headers()

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        status, headers, _body = graph_client._send(
            Request(f"http://127.0.0.1:{server.server_address[1]}/start", method="GET"),
            follow_redirect=False,
        )
    finally:
        server.shutdown()
        thread.join(timeout=2)

    assert status == 302
    assert headers.get("Location") == "https://download.example/secret"


def test_graph_error_includes_the_graph_message():
    body = json.dumps({
        "error": {
            "code": "itemNotFound",
            "message": "The resource could not be found.",
        },
    }).encode()

    with pytest.raises(OSError, match="HTTP 404: itemNotFound: The resource could not be found."):
        raise_graph("File not found", body, 404)


def test_graph_error_keeps_the_raw_body_and_hides_tokens():
    body = json.dumps({
        "error": {
            "code": "sharingFailed",
            "message": "There was a problem sharing, please try again later.",
            "innerError": {"code": "recipientNotFound"},
            "access_token": "secret-value",
        },
    }).encode()

    with pytest.raises(GraphError) as error:
        raise_graph("Could not share dossier", body, 400)

    assert "recipientNotFound" in error.value.raw
    assert "secret-value" not in error.value.raw
    assert "[redacted]" in error.value.raw


def test_redirect_refusal_raises_http_error():
    request = Request("https://graph.example/file", method="GET")

    with pytest.raises(HTTPError):
        graph_transport.RefuseRedirects().redirect_request(
            request,
            io.BytesIO(),
            302,
            "Found",
            HTTPMessage(),
            "https://download.example/file",
        )
