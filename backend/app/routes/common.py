import json
from collections.abc import Awaitable, Callable
from typing import Any, TypeGuard

from fastapi import Request, UploadFile
from fastapi.responses import RedirectResponse, Response
from starlette.datastructures import FormData
from starlette.datastructures import UploadFile as StarletteUploadFile
from starlette.formparsers import MultiPartException

from app.errors import HttpError
from app.json_util import to_jsonable
from app.lib.docs.graph_items import sharepoint_browser_url
from app.request_view import RequestView, UploadFileData


def handler_response(result):
    status = result["status"]

    if status == 204:
        return Response(status_code=204)

    if "json" in result:
        return json_ok_response(status, result["json"])

    headers = result.get("headers") or {}

    return Response(
        content=result.get("content", b""),
        status_code=status,
        media_type=result.get("media_type"),
        headers=headers,
    )


def sharepoint_redirect(result, missing_message):
    """Redirects to the SharePoint URL a handler returned. A URL off SharePoint becomes a 404."""
    if result.get("status") != 302:
        return handler_response(result)

    url = result.get("url")

    if not sharepoint_browser_url(url):
        return json_error_response(404, missing_message)

    return RedirectResponse(url, status_code=302)


async def call_handler(handler, req: RequestView):
    return handler_response(await handler(req))


def json_error_response(status_code, message):
    body = json.dumps({"error": message}, separators=(",", ":")).encode("utf-8")

    return Response(content=body, status_code=status_code, media_type="application/json")


def json_ok_response(status_code, payload):
    body = json.dumps(to_jsonable(payload), ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode(
        "utf-8"
    )

    return Response(content=body, status_code=status_code, media_type="application/json")


JSON_BODY_LIMIT = 5 * 1024 * 1024


def query_as_strings(request: Request):
    result = {}

    for key, value in request.query_params.multi_items():
        result[key] = value

    return result


async def read_limited_body(request: Request, limit):
    chunks = []
    size = 0

    async for chunk in request.stream():
        size += len(chunk)

        if size > limit:
            raise HttpError(413, "Payload too large")

        chunks.append(chunk)

    return b"".join(chunks)


async def read_json_body(request: Request):
    raw = await read_limited_body(request, JSON_BODY_LIMIT)

    if not raw or not raw.strip():
        return {}

    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HttpError(400, "Invalid JSON")

    if parsed is None:
        return {}

    if isinstance(parsed, dict):
        return parsed

    return parsed


MULTIPART_PART_LIMIT = 50 * 1024 * 1024
MULTIPART_REQUEST_LIMIT = 250 * 1024 * 1024
MULTIPART_FIELD_ALLOWANCE = 1024 * 1024
MULTIPART_MAX_FIELDS = 200
UPLOAD_READ_CHUNK = 1024 * 1024
TOO_LARGE_MESSAGE = "Too many files or file too large"


def is_upload(value) -> TypeGuard[StarletteUploadFile]:
    return isinstance(value, (UploadFile, StarletteUploadFile))


async def read_within_part_limit(upload: StarletteUploadFile):
    """Reads an uploaded file into memory, stopping as soon as it passes the per-file limit."""
    if upload.size is not None and upload.size > MULTIPART_PART_LIMIT:
        raise HttpError(413, TOO_LARGE_MESSAGE)

    chunks = []
    size = 0

    while chunk := await upload.read(UPLOAD_READ_CHUNK):
        size += len(chunk)

        if size > MULTIPART_PART_LIMIT:
            raise HttpError(413, TOO_LARGE_MESSAGE)

        chunks.append(chunk)

    return b"".join(chunks)


async def upload_from_file(upload: StarletteUploadFile):
    buffer = await read_within_part_limit(upload)

    return UploadFileData(
        buffer=buffer,
        originalname=upload.filename or "",
        mimetype=upload.content_type or "application/octet-stream",
        size=len(buffer),
    )


def form_text_body(form: FormData, multi_keys=None):
    multi_keys = set(multi_keys or ())
    body = {}
    multi_values = {key: [] for key in multi_keys}

    for key, value in form.multi_items():
        if is_upload(value):
            continue

        if key in multi_values:
            multi_values[key].append(value)
            continue

        body[key] = value

    for key, values in multi_values.items():
        if len(values) == 1:
            body[key] = values[0]
        elif len(values) > 1:
            body[key] = values

    return body


def multipart_body_limit(max_files):
    file_bytes = min(max_files * MULTIPART_PART_LIMIT, MULTIPART_REQUEST_LIMIT)

    return file_bytes + MULTIPART_FIELD_ALLOWANCE


def is_multipart(request: Request):
    content_type = request.headers.get("content-type", "")

    return content_type.strip().lower().startswith("multipart/form-data")


def declared_length(request: Request):
    raw = request.headers.get("content-length")

    if raw is None:
        return None

    try:
        length = int(raw)
    except ValueError:
        raise HttpError(400, "Invalid Content-Length")

    if length < 0:
        raise HttpError(400, "Invalid Content-Length")

    return length


def receive_within_limit(receive, limit):
    received = 0

    async def bounded_receive():
        nonlocal received
        message = await receive()
        received += len(message.get("body", b""))

        if received > limit:
            raise MultiPartException(TOO_LARGE_MESSAGE)

        return message

    return bounded_receive


async def parse_multipart(
    request: Request,
    max_files: int,
    require_access: Callable[[RequestView], Awaitable[Any]],
    params: dict,
):
    """Runs require_access before any of the body is read, so a refused upload is never parsed."""
    await require_access(RequestView(query=query_as_strings(request), params=params))

    if not is_multipart(request):
        raise HttpError(415, "Expected multipart/form-data")

    limit = multipart_body_limit(max_files)
    length = declared_length(request)

    if length is not None and length > limit:
        raise HttpError(413, TOO_LARGE_MESSAGE)

    bounded = Request(request.scope, receive_within_limit(request.receive, limit))

    return await bounded.form(max_files=max_files, max_fields=MULTIPART_MAX_FIELDS)
