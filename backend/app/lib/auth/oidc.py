import base64
import hashlib
import json
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from authlib.jose import JsonWebKey, jwt
from authlib.jose.errors import JoseError

from app.errors import HttpError
from app.lib.auth.config import load_oidc_config
from app.lib.auth.cookies import sign_payload

CACHE_SECONDS = 300
_lock = threading.Lock()
_cache = {"issuer": None, "jwks": None, "metadata": None, "expires_at": 0.0}


class OidcDiscoveryError(RuntimeError):
    pass


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/json"})

    try:
        # URL is built from OIDC_ISSUER config, never from request data.
        with urlopen(request, timeout=10) as response:  # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, UnicodeError) as error:
        raise OidcDiscoveryError("Could not load OIDC discovery metadata") from error


def discovery_url(issuer):
    return f"{issuer}/.well-known/openid-configuration"


def load_discovery():
    config = load_oidc_config()
    issuer = config["issuer"]
    now = time.time()

    with _lock:
        if _cache["metadata"] and _cache["jwks"] and _cache["issuer"] == issuer and _cache["expires_at"] > now:
            return _cache["metadata"], config

    metadata = fetch_json(discovery_url(issuer))
    jwks_uri = metadata.get("jwks_uri") if isinstance(metadata, dict) else None

    if not isinstance(jwks_uri, str) or not jwks_uri.strip():
        raise OidcDiscoveryError("OIDC discovery metadata is missing jwks_uri")

    jwks = fetch_json(jwks_uri.strip())

    with _lock:
        _cache["issuer"] = issuer
        _cache["metadata"] = metadata
        _cache["jwks"] = jwks
        _cache["expires_at"] = now + CACHE_SECONDS

    return metadata, config


def load_jwks():
    _metadata, config = load_discovery()

    with _lock:
        return _cache["jwks"], config


def audience_values(audience):
    if isinstance(audience, list):
        return [str(item) for item in audience if item is not None]

    if audience is None:
        return []

    return [str(audience)]


def claim_matches_audience(claims, audience):
    values = audience_values(claims.get("aud"))

    return audience in values


def decode_access_token(token, *, jwks, issuer, audience):
    if not token or not isinstance(token, str):
        raise HttpError(401, "Authentication required")

    try:
        key_set = JsonWebKey.import_key_set(jwks)
        claims = jwt.decode(token, key_set)
        claims.validate()
    except (JoseError, ValueError, TypeError) as error:
        raise HttpError(401, "Invalid access token") from error

    if str(claims.get("iss") or "").rstrip("/") != issuer:
        raise HttpError(401, "Invalid access token")

    if not claim_matches_audience(claims, audience):
        raise HttpError(401, "Invalid access token")

    return dict(claims)


def validate_access_token(token):
    try:
        jwks, config = load_jwks()
    except OidcDiscoveryError as error:
        raise HttpError(401, "Invalid access token") from error

    return decode_access_token(
        token,
        jwks=jwks,
        issuer=config["issuer"],
        audience=config["audience"],
    )


def pkce_challenge(verifier):
    digest = hashlib.sha256(verifier.encode("utf-8")).digest()

    return base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")


def authorization_url(state, verifier):
    metadata, config = load_discovery()
    endpoint = metadata.get("authorization_endpoint") if isinstance(metadata, dict) else None

    if not isinstance(endpoint, str) or not endpoint:
        raise OidcDiscoveryError("OIDC discovery metadata is missing authorization_endpoint")

    query = urlencode(
        {
            "client_id": config["client_id"],
            "redirect_uri": config["redirect_uri"],
            "response_type": "code",
            "scope": config["scope"],
            "state": state,
            "code_challenge": pkce_challenge(verifier),
            "code_challenge_method": "S256",
        }
    )

    return endpoint + "?" + query


def signed_login_value(state, verifier, expires_at):
    config = load_oidc_config()

    return sign_payload(
        {"state": state, "verifier": verifier, "exp": expires_at},
        config["session_secret"],
    )


def exchange_code(code, verifier):
    config = load_oidc_config()
    metadata, _config = load_discovery()

    return post_token(
        metadata,
        {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": config["redirect_uri"],
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "code_verifier": verifier,
        },
    )


def refresh_tokens(refresh_token):
    config = load_oidc_config()
    metadata, _config = load_discovery()

    return post_token(
        metadata,
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
        },
    )


def end_session_url(id_token):
    config = load_oidc_config()
    post_logout = config["post_logout_redirect_uri"]

    if not post_logout:
        return "/login"

    metadata, _config = load_discovery()
    endpoint = metadata.get("end_session_endpoint") if isinstance(metadata, dict) else None

    if not isinstance(endpoint, str) or not endpoint:
        return "/login"

    query = {
        "client_id": config["client_id"],
        "post_logout_redirect_uri": post_logout,
    }

    if id_token:
        query["id_token_hint"] = id_token

    return endpoint + "?" + urlencode(query)


def post_token(metadata, form):
    endpoint = metadata.get("token_endpoint") if isinstance(metadata, dict) else None

    if not isinstance(endpoint, str) or not endpoint:
        raise HttpError(401, "Sign-in could not be completed")

    request = Request(
        endpoint,
        data=urlencode(form).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )

    try:
        # Endpoint comes from the issuer's discovery metadata, never from request data.
        with urlopen(request, timeout=15) as response:  # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, UnicodeError) as error:
        raise HttpError(401, "Sign-in could not be completed") from error

    if not isinstance(payload, dict) or not isinstance(payload.get("access_token"), str):
        raise HttpError(401, "Sign-in could not be completed")

    return payload
