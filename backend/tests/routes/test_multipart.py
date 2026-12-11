import asyncio
from io import BytesIO

import pytest
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException
from starlette.requests import Request

from app.errors import HttpError
from app.routes import common as multipart_mod
from app.routes.common import (
    is_upload,
    multipart_body_limit,
    parse_multipart,
    read_limited_body,
    upload_from_file,
)

BOUNDARY = "testboundary"


async def allow_all(_view):
    return None


def multipart_payload(file_bytes):
    return (
        f"--{BOUNDARY}\r\n"
        'Content-Disposition: form-data; name="note"\r\n\r\n'
        "hello\r\n"
        f"--{BOUNDARY}\r\n"
        'Content-Disposition: form-data; name="file"; filename="a.txt"\r\n'
        "Content-Type: text/plain\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{BOUNDARY}--\r\n".encode()


def make_request(body, content_type, content_length=None, chunk_size=1024):
    headers = [(b"content-type", content_type.encode())]

    if content_length is not None:
        headers.append((b"content-length", str(content_length).encode()))

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/upload",
        "headers": headers,
        "query_string": b"",
        "app": object(),
    }
    chunks = [body[i : i + chunk_size] for i in range(0, len(body), chunk_size)] or [b""]
    messages = [
        {"type": "http.request", "body": chunk, "more_body": index < len(chunks) - 1}
        for index, chunk in enumerate(chunks)
    ]

    async def receive():
        return messages.pop(0)

    return Request(scope, receive)


def multipart_request(body, content_length=None):
    return make_request(body, f"multipart/form-data; boundary={BOUNDARY}", content_length)


def test_small_upload_is_parsed():
    body = multipart_payload(b"file contents")
    form = asyncio.run(parse_multipart(multipart_request(body, len(body)), 1, allow_all, {}))

    upload = form["file"]

    assert form["note"] == "hello"
    assert is_upload(upload)
    assert asyncio.run(upload.read()) == b"file contents"


def test_urlencoded_body_is_rejected():
    request = make_request(b"a=1;b=2", "application/x-www-form-urlencoded", 7)

    with pytest.raises(HttpError) as error:
        asyncio.run(parse_multipart(request, 1, allow_all, {}))

    assert error.value.status_code == 415


def test_declared_length_over_limit_is_rejected_before_reading():
    request = multipart_request(b"", content_length=multipart_body_limit(1) + 1)

    with pytest.raises(HttpError) as error:
        asyncio.run(parse_multipart(request, 1, allow_all, {}))

    assert error.value.status_code == 413


def test_negative_declared_length_is_rejected():
    request = multipart_request(b"", content_length=-1)

    with pytest.raises(HttpError) as error:
        asyncio.run(parse_multipart(request, 1, allow_all, {}))

    assert error.value.status_code == 400


def test_streamed_body_over_limit_stops_parsing(monkeypatch):
    monkeypatch.setattr(multipart_mod, "MULTIPART_PART_LIMIT", 2048)
    monkeypatch.setattr(multipart_mod, "MULTIPART_FIELD_ALLOWANCE", 0)
    body = multipart_payload(b"x" * 10_000)

    with pytest.raises(HTTPException) as error:
        asyncio.run(parse_multipart(multipart_request(body), 1, allow_all, {}))

    assert error.value.status_code == 400


def test_body_limit_grows_with_files_up_to_request_cap():
    assert multipart_body_limit(1) < multipart_body_limit(2)
    assert multipart_body_limit(50) == multipart_body_limit(500)


def test_json_body_over_limit_is_rejected():
    request = make_request(b"x" * 5000, "application/json")

    with pytest.raises(HttpError) as error:
        asyncio.run(read_limited_body(request, 4096))

    assert error.value.status_code == 413


def test_json_body_within_limit_is_returned():
    request = make_request(b'{"a":1}', "application/json")

    assert asyncio.run(read_limited_body(request, 4096)) == b'{"a":1}'


def test_refused_access_stops_before_the_body_is_read():
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/upload",
        "headers": [(b"content-type", f"multipart/form-data; boundary={BOUNDARY}".encode())],
        "query_string": b"",
        "app": object(),
    }

    async def receive():
        raise AssertionError("the body was read before the permission check")

    async def refuse(_view):
        raise HttpError(403, "No")

    with pytest.raises(HttpError) as error:
        asyncio.run(parse_multipart(Request(scope, receive), 1, refuse, {"facultyId": "7"}))

    assert error.value.status_code == 403


def test_access_check_gets_the_route_params():
    body = multipart_payload(b"file contents")
    seen = []

    async def remember(view):
        seen.append(view.params)

    asyncio.run(parse_multipart(multipart_request(body, len(body)), 1, remember, {"reviewId": "9"}))

    assert seen == [{"reviewId": "9"}]


def test_file_within_the_limit_is_read_whole(monkeypatch):
    monkeypatch.setattr(multipart_mod, "UPLOAD_READ_CHUNK", 4)
    upload = UploadFile(BytesIO(b"file contents"), filename="a.pdf")

    data = asyncio.run(upload_from_file(upload))

    assert data.buffer == b"file contents"
    assert data.size == 13
    assert data.originalname == "a.pdf"


def test_oversized_file_is_refused_by_its_recorded_size(monkeypatch):
    monkeypatch.setattr(multipart_mod, "MULTIPART_PART_LIMIT", 2048)
    source = BytesIO(b"x" * 10_000)
    upload = UploadFile(source, size=10_000, filename="big.pdf")

    with pytest.raises(HttpError) as error:
        asyncio.run(upload_from_file(upload))

    assert error.value.status_code == 413
    assert source.tell() == 0


def test_oversized_file_stops_reading_at_the_limit(monkeypatch):
    monkeypatch.setattr(multipart_mod, "MULTIPART_PART_LIMIT", 2048)
    monkeypatch.setattr(multipart_mod, "UPLOAD_READ_CHUNK", 1024)
    source = BytesIO(b"x" * 10_000)
    upload = UploadFile(source, filename="big.pdf")

    with pytest.raises(HttpError) as error:
        asyncio.run(upload_from_file(upload))

    assert error.value.status_code == 413
    assert source.tell() == 3072
