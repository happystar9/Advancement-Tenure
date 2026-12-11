from app.errors import HttpError
from app.lib.js_values import js_integer


def parse_positive_int(value):
    parsed = js_integer(value)

    if parsed is None or parsed < 1:
        return None

    return parsed


def require_id(value, noun):
    """Returns value as a positive int or raises a 400 "Invalid <noun> id"."""
    parsed = parse_positive_int(value)

    if not parsed:
        raise HttpError(400, f"Invalid {noun} id")

    return parsed
