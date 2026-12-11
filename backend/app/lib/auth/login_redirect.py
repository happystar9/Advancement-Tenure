import json
import secrets
import time
from urllib.parse import quote

from fastapi.responses import RedirectResponse, Response

from app.errors import HttpError
from app.lib.auth.config import OidcConfigError, load_oidc_config
from app.lib.auth.cookies import (
    LOGIN_COOKIE,
    SESSION_COOKIE,
    clear_auth_cookies,
    clear_login_cookie,
    read_payload,
    set_login_cookie,
    set_session_cookie,
)
from app.lib.auth.oidc import (
    OidcDiscoveryError,
    authorization_url,
    end_session_url,
    exchange_code,
    signed_login_value,
    validate_access_token,
)
from app.lib.auth.sessions import create_session, delete_session


def config_error_response():
    body = json.dumps({"error": "Sign-in is not configured"}, separators=(",", ":")).encode("utf-8")

    return Response(content=body, status_code=500, media_type="application/json")


def login_error_redirect(message):
    response = RedirectResponse("/login?error=" + quote(message), status_code=302)

    clear_auth_cookies(response)

    return response


def start_login():
    try:
        state = secrets.token_urlsafe(24)
        verifier = secrets.token_urlsafe(48)
        url = authorization_url(state, verifier)
        cookie = signed_login_value(state, verifier, time.time() + 600)
    except (OidcConfigError, OidcDiscoveryError):
        return config_error_response()

    response = RedirectResponse(url, status_code=302)

    set_login_cookie(response, cookie)

    return response


async def finish_login(request):
    if request.query_params.get("error"):
        return login_error_redirect("Sign-in was cancelled")

    code = request.query_params.get("code")
    state = request.query_params.get("state")

    if not isinstance(code, str) or not code or not isinstance(state, str) or not state:
        return login_error_redirect("Sign-in could not be completed")

    try:
        config = load_oidc_config()
        payload = read_payload(request.cookies.get(LOGIN_COOKIE), config["session_secret"])
        verifier = payload.get("verifier") if payload else None

        if payload is None or payload.get("state") != state or not isinstance(verifier, str) or not verifier:
            return login_error_redirect("Sign-in could not be completed")

        tokens = exchange_code(code, verifier)

        claims = validate_access_token(tokens["access_token"])
        session_id, record = await create_session(tokens, claims.get("sub"))
    except (HttpError, OidcConfigError, OidcDiscoveryError):
        return login_error_redirect("Sign-in could not be completed")

    response = RedirectResponse("/login", status_code=302)

    clear_login_cookie(response)
    set_session_cookie(response, session_id, record["cookie_max_age"])

    return response


async def logout(request):
    session = await delete_session(request.cookies.get(SESSION_COOKIE))
    id_token = session.get("id_token") if session else ""

    try:
        target = end_session_url(id_token)
    except (OidcConfigError, OidcDiscoveryError, HttpError):
        target = "/login"

    response = RedirectResponse(target or "/login", status_code=302)

    clear_auth_cookies(response)

    return response
