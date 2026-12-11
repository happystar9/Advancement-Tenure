import math
import re
from datetime import date, datetime, timezone


def as_date(value):
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    try:
        return date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        return None


def parse_js_date(value):
    if value is None or value is False or value == "":
        return None

    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)

    text = str(value).strip()

    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        year, month, day = (int(part) for part in text.split("-"))

        try:
            return datetime(year, month, day, tzinfo=timezone.utc)
        except ValueError:
            return None

    normalized = text.replace("Z", "+00:00")

    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


def to_iso_timestamp(value):
    if not value:
        return None

    parsed = parse_js_date(value)

    if parsed is None:
        return None

    return parsed.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def to_iso_date(value):
    stamp = to_iso_timestamp(value)

    if stamp is None:
        return None

    return stamp[:10]


def js_number(value):
    if isinstance(value, bool):
        return float(int(value))

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        try:
            return float(value.strip() or "0")
        except ValueError:
            return None

    if value is None:
        return 0.0

    return None


def js_integer(value):
    number = js_number(value)

    if number is None or not math.isfinite(number) or not number.is_integer():
        return None

    return int(number)
