from datetime import datetime, timezone

from app.lib.school_zone import SCHOOL_ZONE

ACTION_VERBS = {
    "view": "viewed",
    "add": "added",
    "edit": "edited",
    "remove": "removed",
    "sync": "synced",
}

TABLE_LABELS = {
    "review": "a review",
    "comprehensive_review": "a comprehensive review",
    "course_observation": "a course observation",
    "doc": "a document",
    "dossier": "a dossier",
    "dossier_folder": "a dossier folder",
    "dossier_doc": "a dossier document",
    "faculty": "faculty records",
    "sample": "a sample document",
    "audit_logs": "the audit logs",
}

DETAIL_LABELS = {
    "actingAs": "Acting as",
    "names": "Files",
    "path": "Page",
    "tab": "Tab",
    "kind": "Type",
}

HIDDEN_DETAIL_KEYS = {"actingAs", "kind"}


def humanize_key(key):
    if key in DETAIL_LABELS:
        return DETAIL_LABELS[key]

    words = []
    current = ""

    for char in str(key).replace("_", " "):
        if char.isupper() and current and not current.endswith(" "):
            words.append(current)
            current = char.lower()
        else:
            current += char

    words.append(current)
    text = " ".join(word.strip() for word in words if word.strip())

    return text[:1].upper() + text[1:]


def table_label(table_name):
    if table_name in TABLE_LABELS:
        return TABLE_LABELS[table_name]

    return str(table_name or "a record").replace("_", " ")


def describe_action(action, table_name, details):
    details = details if isinstance(details, dict) else {}

    if table_name == "login":
        return {"verb": "signed in", "targetLabel": ""}

    if table_name == "page":
        target = details.get("tab") or details.get("path") or "a page"

        return {"verb": "opened", "targetLabel": target}

    return {
        "verb": ACTION_VERBS.get(action, str(action or "changed")),
        "targetLabel": table_label(table_name),
    }


def format_detail_value(value):
    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, list):
        return ", ".join(format_detail_value(item) for item in value)

    if isinstance(value, dict):
        return ", ".join(f"{humanize_key(key)}: {format_detail_value(item)}" for key, item in value.items())

    if value is None:
        return "None"

    return str(value)


def detail_rows(details):
    if not isinstance(details, dict):
        return []

    return [
        {"label": humanize_key(key), "value": format_detail_value(value)}
        for key, value in details.items()
        if key not in HIDDEN_DETAIL_KEYS
    ]


AUDIT_ZONE = SCHOOL_ZONE
WORKDAY_START_HOUR = 7
WORKDAY_END_HOUR = 19
SATURDAY = 5

UNKNOWN_ACTOR = "unknown_actor"
MASQUERADING = "masquerading"
REMOVAL = "removal"
AFTER_HOURS = "after_hours"
LEGACY_UNUSUAL = "unusual"

REASON_LABELS = {
    UNKNOWN_ACTOR: "Unknown person",
    MASQUERADING: "Masquerading",
    REMOVAL: "Removal",
    AFTER_HOURS: "After hours",
    LEGACY_UNUSUAL: "Unusual",
}


def is_after_hours(moment):
    local = moment.astimezone(AUDIT_ZONE)

    if local.weekday() >= SATURDAY:
        return True

    return local.hour < WORKDAY_START_HOUR or local.hour >= WORKDAY_END_HOUR


def find_unusual_reasons(actor, entry, moment=None):
    moment = moment or datetime.now(timezone.utc)
    reasons = []

    if actor.get("isUnusual"):
        reasons.append(UNKNOWN_ACTOR)

    if actor.get("actingAs"):
        reasons.append(MASQUERADING)

    if entry.get("action") == "remove":
        reasons.append(REMOVAL)

    if is_after_hours(moment):
        reasons.append(AFTER_HOURS)

    return reasons


def reason_badges(reasons, is_unusual):
    keys = [key for key in (reasons or []) if key in REASON_LABELS]

    if not keys and is_unusual:
        keys = [LEGACY_UNUSUAL]

    return [{"key": key, "label": REASON_LABELS[key]} for key in keys]
