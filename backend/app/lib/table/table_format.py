from datetime import datetime, timezone

from app.lib.js_values import as_date, parse_js_date, to_iso_date
from app.lib.people.names import full_name
from app.lib.school_zone import school_today
from app.lib.semester_sequence import academic_year_start, academic_year_text

REVIEW_TYPE_LABELS = {
    "interim": "Interim",
    "advancement_+_tenure": "Advancement + Tenure",
    "advancement_+_interim": "Advancement + Interim",
}


def format_label(value):
    if not value:
        return "—"

    text = str(value)

    if text in REVIEW_TYPE_LABELS:
        return REVIEW_TYPE_LABELS[text]

    return " ".join(
        word[:1].upper() + word[1:]
        for word in text.split("_")
    )


def format_date(value):
    if not value:
        return "—"

    if to_iso_date(value) is None:
        return str(value)

    return to_iso_date(value)


def academic_year_from_date(value):
    if not value:
        return ""

    if isinstance(value, datetime):
        parsed = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        parsed = parsed.astimezone(timezone.utc)
    else:
        parsed = parse_js_date(value)

    if parsed is None:
        return ""

    return academic_year_text(academic_year_start(parsed.year, parsed.month))


def is_past_due(value, today=None):
    """A due date is past from the next day on, by the school's calendar."""
    due = as_date(value) if value else None
    current = (as_date(today) if today else None) or school_today()

    return due is not None and due < current


def person_name(first_name, last_name):
    return full_name(first_name, last_name, "Unknown")


MOU_FILE_KEYS = ("mouFileCount", "mouUploadedAt")


# Files arrive newest first, so the first one dates the row for sorting.
def mou_file_fields(files):
    listed = files or []
    newest = listed[0] if listed else {}

    return {
        "mouFileCount": len(listed),
        "mouUploadedAt": newest.get("uploadedAt") or "",
    }


# Upload details stay with Academic Affairs; every other role keeps only the yes/no hasMou.
def without_mou_files(rows):
    return [{key: value for key, value in row.items() if key not in MOU_FILE_KEYS} for row in rows]
