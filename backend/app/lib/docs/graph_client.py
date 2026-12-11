import json
import os
import re
import threading
import time
from urllib.parse import quote, urlencode
from urllib.request import Request

from app.lib.docs.graph_error import raise_graph
from app.lib.docs.graph_transport import send_request

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"
APP_FOLDER = "app-files"
SIMPLE_UPLOAD_LIMIT = 4 * 1024 * 1024
UPLOAD_CHUNK_BYTES = 320 * 1024 * 10
_CONFIG_KEYS = (
    "AZURE_TENANT_ID",
    "AZURE_CLIENT_ID",
    "AZURE_CLIENT_SECRET",
    "SHAREPOINT_HOSTNAME",
    "SHAREPOINT_SITE_PATH",
)
_cache_lock = threading.Lock()
_cache = {"token": None, "expires_at": 0.0, "drive_id": None}


def require_config():
    values = {}
    missing = False

    for key in _CONFIG_KEYS:
        value = os.environ.get(key, "").strip()

        if not value:
            missing = True
        else:
            values[key] = value

    if missing:
        raise RuntimeError("SharePoint configuration is not set")

    return values


def clear_cache():
    with _cache_lock:
        _cache["token"] = None
        _cache["expires_at"] = 0.0
        _cache["drive_id"] = None


def safe_storage_path(path, error_message):
    text = str(path or "").replace("\\", "/").strip("/")
    parts = text.split("/") if text else []

    if not parts or any(not _segment_ok(part) for part in parts):
        raise OSError(error_message)

    return "/".join(parts)


def encode_storage_path(path):
    return "/".join(quote(part, safe="") for part in path.split("/"))


def _segment_ok(part):
    if not part or part in {".", ".."} or len(part) > 200:
        return False

    if part.endswith(".") or part.endswith(" "):
        return False

    return re.search(r'["*:<>?\\|/]', part) is None


def _header(headers, name):
    if headers is None:
        return None

    value = headers.get(name)

    if value:
        return value

    return headers.get(name.lower())


def _send(request, follow_redirect):
    return send_request(request, follow_redirect)


def _request(url, data=None, method="GET", content_type=None, extra_headers=None, send_auth=True):
    request = Request(url, data=data, method=method)

    if content_type:
        request.add_header("Content-Type", content_type)

    if extra_headers:
        for key, value in extra_headers.items():
            request.add_header(key, value)

    if not send_auth:
        return _send(request, follow_redirect=False)

    token = access_token()
    request.add_header("Authorization", f"Bearer {token}")
    status, headers, body = _send(request, follow_redirect=False)

    if status != 401:
        return status, headers, body

    _forget_token(token)
    request.add_header("Authorization", f"Bearer {access_token()}")

    return _send(request, follow_redirect=False)


def _forget_token(token):
    with _cache_lock:
        if _cache["token"] == token:
            _cache["token"] = None
            _cache["expires_at"] = 0.0


def _json_body(body, error_message):
    try:
        payload = json.loads(body.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, json.JSONDecodeError):
        raise_graph(error_message, body)

    if not isinstance(payload, dict):
        raise_graph(error_message, body)

    return payload


def _ok(status):
    return 200 <= status < 300


def access_token():
    with _cache_lock:
        token = _cache["token"]
        expires_at = _cache["expires_at"]

    if token and time.time() < expires_at:
        return token

    config = require_config()
    body = urlencode({
        "client_id": config["AZURE_CLIENT_ID"],
        "client_secret": config["AZURE_CLIENT_SECRET"],
        "scope": "https://graph.microsoft.com/.default",
        "grant_type": "client_credentials",
    }).encode("utf-8")
    tenant = quote(config["AZURE_TENANT_ID"], safe="")
    status, _headers, response = _request(
        f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
        body,
        "POST",
        "application/x-www-form-urlencoded",
        send_auth=False,
    )

    if not _ok(status):
        raise_graph("Could not reach SharePoint", response, status)

    payload = _json_body(response, "Could not reach SharePoint")
    token = payload.get("access_token")
    expires_in = payload.get("expires_in")

    if not isinstance(token, str) or not token:
        raise OSError("Could not reach SharePoint")

    try:
        lifetime = int(expires_in or 0)
    except (TypeError, ValueError):
        lifetime = 0

    with _cache_lock:
        _cache["token"] = token
        _cache["expires_at"] = time.time() + max(lifetime - 60, 0)

    return token


def _site_path():
    config = require_config()
    path = config["SHAREPOINT_SITE_PATH"]

    if not path.startswith("/"):
        path = f"/{path}"

    return config["SHAREPOINT_HOSTNAME"].strip("/"), path.rstrip("/")


def drive_id():
    with _cache_lock:
        cached = _cache["drive_id"]

    if cached:
        return cached

    host, path = _site_path()
    status, _headers, body = _request(f"{GRAPH_ROOT}/sites/{host}:{path}")

    if not _ok(status):
        raise_graph("Could not reach SharePoint", body, status)

    site_id = _json_body(body, "Could not reach SharePoint").get("id")

    if not isinstance(site_id, str) or not site_id:
        raise OSError("Could not reach SharePoint")

    status, _headers, body = _request(
        f"{GRAPH_ROOT}/sites/{quote(site_id, safe='')}/drive"
    )

    if not _ok(status):
        raise_graph("Could not reach SharePoint", body, status)

    found = _json_body(body, "Could not reach SharePoint").get("id")

    if not isinstance(found, str) or not found:
        raise OSError("Could not reach SharePoint")

    with _cache_lock:
        _cache["drive_id"] = found

    return found


def _item_url(path, error_message, suffix):
    stored = encode_storage_path(safe_storage_path(path, error_message))

    return f"{GRAPH_ROOT}/drives/{drive_id()}/root:/{APP_FOLDER}/{stored}{suffix}"


def _upload_simple(filename, payload):
    status, _headers, _body = _request(
        _item_url(filename, "Could not save file", ":/content"),
        payload,
        "PUT",
        "application/octet-stream",
    )

    if not _ok(status):
        raise OSError("Could not save file")


def _put_chunk(upload_url, payload, start, total):
    end = min(start + UPLOAD_CHUNK_BYTES, total)
    status, _headers, _body = _request(
        upload_url,
        payload[start:end],
        "PUT",
        "application/octet-stream",
        {"Content-Range": f"bytes {start}-{end - 1}/{total}"},
        send_auth=False,
    )
    finished = end >= total

    if finished and status not in (200, 201):
        raise OSError("Could not save file")

    if not finished and status != 202:
        raise OSError("Could not save file")

    return end


def _upload_session(filename, payload):
    status, _headers, body = _request(
        _item_url(filename, "Could not save file", ":/createUploadSession"),
        json.dumps({"item": {"@microsoft.graph.conflictBehavior": "replace"}}).encode("utf-8"),
        "POST",
        "application/json",
    )

    if not _ok(status):
        raise OSError("Could not save file")

    upload_url = _json_body(body, "Could not save file").get("uploadUrl")

    if not isinstance(upload_url, str) or not upload_url.startswith("https://"):
        raise OSError("Could not save file")

    start = 0
    total = len(payload)

    while start < total:
        start = _put_chunk(upload_url, payload, start, total)


def upload_bytes(filename, payload):
    if len(payload) <= SIMPLE_UPLOAD_LIMIT:
        _upload_simple(filename, payload)
        return

    _upload_session(filename, payload)


def download_bytes(filename, convert_to=None):
    suffix = f":/content?format={quote(convert_to, safe='')}" if convert_to else ":/content"
    status, headers, body = _request(_item_url(filename, "File not found", suffix))

    if status in (301, 302, 303, 307, 308):
        location = _header(headers, "Location")

        if not isinstance(location, str) or not location.startswith(("https://", "http://")):
            raise OSError("File not found")

        request = Request(location, method="GET")
        status, _headers, body = _send(request, follow_redirect=True)

    if not _ok(status):
        raise_graph("File not found", body, status)

    return body


def remove_file(filename):
    status, _headers, _body = _request(
        _item_url(filename, "Could not delete file", ""),
        method="DELETE",
    )

    if status == 404:
        return

    if not _ok(status):
        raise OSError("Could not delete file")


