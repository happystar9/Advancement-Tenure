import json
from typing import NoReturn

_SECRET_KEYS = {
    "access_token",
    "assertion",
    "authorization",
    "client_assertion",
    "client_secret",
    "id_token",
    "refresh_token",
}


class GraphError(OSError):
    def __init__(self, message, raw="", status=None, code=""):
        super().__init__(message)
        self.raw = raw
        self.status = status
        self.code = code


def raise_graph(fallback, body=None, status=None) -> NoReturn:
    detail = _graph_detail(body)
    prefix = fallback if status is None else f"{fallback}: HTTP {status}"
    message = f"{prefix}: {detail[:400]}" if detail else prefix

    raise GraphError(message, _raw_error(body), status, _graph_code(body))


def _graph_code(body):
    try:
        payload = json.loads(bytes(body).decode("utf-8")) if body else None
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError):
        return ""

    error = payload.get("error") if isinstance(payload, dict) else None

    if isinstance(error, dict):
        return str(error.get("code") or "")

    return error if isinstance(error, str) else ""


def _graph_detail(body):
    if not body:
        return ""

    try:
        payload = json.loads(bytes(body).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError):
        return ""

    if not isinstance(payload, dict):
        return ""

    error = payload.get("error")

    if isinstance(error, dict):
        code = str(error.get("code") or "")
        message = str(error.get("message") or "")

        return f"{code}: {message}".strip(": ")

    description = payload.get("error_description")

    if isinstance(error, str) and isinstance(description, str) and description:
        return f"{error}: {description}"

    if isinstance(error, str):
        return error

    if isinstance(description, str):
        return description

    return ""


def _raw_error(body):
    if not body:
        return ""

    try:
        payload = json.loads(bytes(body).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError):
        return ""

    if not isinstance(payload, dict):
        return ""

    error = payload.get("error")
    logged = error if isinstance(error, dict) else payload

    return json.dumps(_redact(logged), ensure_ascii=True)[:4000]


def _redact(value):
    if isinstance(value, dict):
        return {
            key: "[redacted]" if str(key).lower() in _SECRET_KEYS else _redact(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_redact(item) for item in value]

    if isinstance(value, str) and value.lower().startswith("bearer "):
        return "[redacted]"

    return value
