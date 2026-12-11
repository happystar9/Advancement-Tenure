"""Links back into the app for email buttons. APP_BASE_URL is the address people open the
app at, such as http://localhost:5173. Without it, emails go out with no links."""

import os
from urllib.parse import urlencode

SETTINGS_PATH = "/notification-settings"


def app_url(path="", params=None):
    base = os.environ.get("APP_BASE_URL", "").strip().rstrip("/")

    if not base:
        return None

    query = f"?{urlencode(params)}" if params else ""

    return f"{base}{path}{query}"


def settings_url():
    """Goes through /open so a signed-out person lands on the page after signing in."""
    return app_url("/open", {"to": SETTINGS_PATH})
