import os
from urllib.parse import urlsplit

from app.routes.common import json_error_response

CSRF_HEADER = "x-requested-with"
CSRF_HEADER_VALUE = "facultyreviews"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def app_origin():
    parts = urlsplit(os.environ.get("OIDC_REDIRECT_URI", "").strip())

    if not parts.scheme or not parts.netloc:
        return ""

    return f"{parts.scheme}://{parts.netloc}".lower()


def should_check(method, path):
    return path.startswith("/api/") and method.upper() not in SAFE_METHODS


def is_same_origin(origin):
    if not origin:
        return True

    expected = app_origin()

    return bool(expected) and origin.strip().rstrip("/").lower() == expected


def is_allowed_request(method, path, headers):
    if not should_check(method, path):
        return True

    if headers.get(CSRF_HEADER) != CSRF_HEADER_VALUE:
        return False

    return is_same_origin(headers.get("origin"))


async def csrf_middleware(request, call_next):
    if not is_allowed_request(request.method, request.scope["path"], request.headers):
        return json_error_response(403, "Cross-site request blocked")

    return await call_next(request)
