import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# Same-origin API path so the page CSP can keep img-src at 'self'. The API
# fetches the image from the photo host; the client deployment never does.
ID_PHOTO_URL = "/api/people/photos/{badger_id}"
ID_PHOTO_SOURCE_URL = "https://idphotos.snow.edu/{badger_id}.jpg"
ID_PHOTO_TIMEOUT_SECONDS = 5
ID_PHOTO_MAX_BYTES = 5 * 1024 * 1024
BADGER_ID_PATTERN = re.compile(r"[A-Za-z0-9]{1,16}")


def id_photo_url(badger_id):
    badger_id = str(badger_id or "").strip()

    if not badger_id:
        return None

    return ID_PHOTO_URL.format(badger_id=badger_id)


def is_valid_badger_id(badger_id):
    return bool(BADGER_ID_PATTERN.fullmatch(str(badger_id or "")))


def fetch_id_photo(badger_id):
    """Returns (bytes, content_type), or None when there is no usable photo."""
    if not is_valid_badger_id(badger_id):
        return None

    # No cookies or auth headers are forwarded, so app sessions never reach
    # the photo host.
    request = Request(
        ID_PHOTO_SOURCE_URL.format(badger_id=badger_id),
        headers={"Accept": "image/*"},
    )

    try:
        # Host is a constant and badger_id is letters and digits only, so the
        # URL is never controlled by request data.
        with urlopen(request, timeout=ID_PHOTO_TIMEOUT_SECONDS) as response:  # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
            content_type = response.headers.get("Content-Type", "")
            body = response.read(ID_PHOTO_MAX_BYTES + 1)
    except (HTTPError, URLError, TimeoutError, OSError):
        return None

    if not content_type.startswith("image/") or not body or len(body) > ID_PHOTO_MAX_BYTES:
        return None

    return body, content_type
