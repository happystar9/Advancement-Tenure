from app.errors import HttpError
from app.lib.auth.config import OidcConfigError
from app.lib.auth.cookies import SESSION_COOKIE
from app.lib.auth.identity import identity_from_claims, reset_identity, set_identity
from app.lib.auth.oidc import OidcDiscoveryError, validate_access_token
from app.lib.auth.sessions import current_session
from app.routes.common import json_error_response

PUBLIC_PATHS = {
    "/api/auth/login",
    "/api/auth/callback",
    "/api/auth/logout",
}


def should_protect(path):
    return path.startswith("/api/") and path not in PUBLIC_PATHS


# Same path the router matches. request.url.path is rebuilt from the Host
# header, so a crafted Host can make it differ from the route that runs.
def routed_path(request):
    return request.scope["path"]


async def oidc_middleware(request, call_next):
    if not should_protect(routed_path(request)):
        return await call_next(request)

    session_id = request.cookies.get(SESSION_COOKIE) if request.cookies else None

    try:
        session = await current_session(session_id) if session_id else None

        if session is None:
            return json_error_response(401, "Authentication required")

        claims = validate_access_token(session["access_token"])
        identity = await identity_from_claims(claims)
    except HttpError as error:
        return json_error_response(error.status_code, str(error))
    except (OidcConfigError, OidcDiscoveryError):
        return json_error_response(401, "Authentication required")

    identity["activeRole"] = session.get("active_role")
    identity["activeFacultyId"] = session.get("active_faculty_id")
    identity["activeStaffId"] = session.get("active_staff_id")
    identity["activeReviewId"] = session.get("active_review_id")
    identity["activeDossierId"] = session.get("active_dossier_id")
    request.state.session_id = session_id
    token_ctx = set_identity(identity)
    request.state.identity = identity

    try:
        return await call_next(request)
    finally:
        reset_identity(token_ctx)
