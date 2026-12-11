import os
from urllib.parse import urlparse

REQUIRED_KEYS = (
    "OIDC_ISSUER",
    "OIDC_AUDIENCE",
    "OIDC_EMAIL_CLAIM",
    "OIDC_CLIENT_ID",
    "OIDC_CLIENT_SECRET",
    "OIDC_REDIRECT_URI",
    "OIDC_SESSION_SECRET",
)


LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


class OidcConfigError(RuntimeError):
    pass


def strip_slash(value):
    return value.rstrip("/") if value else ""


def cookie_secure():
    redirect_uri = os.environ.get("OIDC_REDIRECT_URI", "").strip()

    return urlparse(redirect_uri).hostname not in LOCAL_HOSTS


def load_oidc_config():
    values = {}
    missing = []

    for key in REQUIRED_KEYS:
        value = os.environ.get(key, "").strip()

        if not value:
            missing.append(key)
        else:
            values[key] = value

    if missing:
        raise OidcConfigError("OIDC configuration is not set")

    return {
        "issuer": strip_slash(values["OIDC_ISSUER"]),
        "audience": values["OIDC_AUDIENCE"],
        "email_claim": values["OIDC_EMAIL_CLAIM"],
        "client_id": values["OIDC_CLIENT_ID"],
        "client_secret": values["OIDC_CLIENT_SECRET"],
        "redirect_uri": values["OIDC_REDIRECT_URI"],
        "post_logout_redirect_uri": os.environ.get("OIDC_POST_LOGOUT_REDIRECT_URI", "").strip(),
        "session_secret": values["OIDC_SESSION_SECRET"],
        "scope": os.environ.get("OIDC_SCOPE", "").strip() or "openid profile email",
        "cookie_secure": cookie_secure(),
    }
