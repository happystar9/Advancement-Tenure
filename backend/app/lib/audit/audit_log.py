from datetime import date, datetime, time, timedelta

from app.lib.audit.audit_labels import (
    AUDIT_ZONE,
    LEGACY_UNUSUAL,
    REASON_LABELS,
    describe_action,
    detail_rows,
    reason_badges,
)
from app.lib.audit.page_view import format_role_name
from app.lib.request_ids import parse_positive_int
from app.lib.js_values import to_iso_timestamp


def file_names_from_details(details):
    if not isinstance(details, dict) or not isinstance(details.get("names"), list):
        return []

    return [name for name in (str(entry).strip() for entry in details["names"]) if name]


def format_audit_summary(summary, details):
    text = str(summary or "").strip()
    listed = ", ".join(file_names_from_details(details))

    if not listed or listed in text:
        return text

    return f"{text} ({listed})" if text else listed


def acting_as_from_details(details):
    acting_as = details.get("actingAs") if isinstance(details, dict) else None

    if not isinstance(acting_as, dict):
        return None

    return {
        "name": acting_as.get("personName") or "Unknown",
        "roleLabel": format_role_name(acting_as.get("roleName")),
    }


def to_audit_log_entry(log):
    details = log.get("details")
    table_name = log.get("tableName")
    row_id = log.get("rowId")

    return {
        "id": log.get("id"),
        "createdAt": to_iso_timestamp(log.get("createdAt")),
        "action": log.get("action"),
        "actor": {
            "name": log.get("personName") or "Unknown",
            "roleLabel": format_role_name(log.get("roleName")),
            "staffId": log.get("staffId"),
            "facultyId": log.get("facultyId"),
        },
        "actingAs": acting_as_from_details(details),
        **describe_action(log.get("action"), table_name, details),
        "target": {"tableName": table_name, "rowId": row_id} if row_id is not None else None,
        "summary": format_audit_summary(log.get("summary"), details),
        "details": detail_rows(details),
        "reasons": reason_badges(log.get("unusualReasons"), log.get("isUnusual")),
    }


PAGE_SIZE = 50
MAX_SEARCH_LENGTH = 128
ACTIVITY_ACTIONS = ("add", "edit", "remove", "sync")

AREA_TABLES = {
    "reviews": ["review", "comprehensive_review", "course_observation"],
    "dossiers": ["dossier", "dossier_folder", "dossier_doc", "doc"],
    "faculty": ["faculty"],
    "samples": ["sample"],
    "sign-ins": ["login"],
    "pages": ["page"],
}


def local_day_start(value):
    try:
        day = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None

    return datetime.combine(day, time.min, tzinfo=AUDIT_ZONE)


def escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def parse_audit_log_filters(query):
    query = query or {}
    search = query.get("search")
    action = query.get("action")
    reason = query.get("reason")

    return {
        "tab": "access" if query.get("tab") == "access" else "activity",
        "from": local_day_start(query.get("from")),
        "to": local_day_start(query.get("to")),
        "search": search.strip()[:MAX_SEARCH_LENGTH] if isinstance(search, str) else "",
        "action": action if action in ACTIVITY_ACTIONS else "",
        "area": query.get("area") if query.get("area") in AREA_TABLES else "",
        "tableName": query.get("tableName") or "",
        "rowId": parse_positive_int(query.get("rowId")),
        "isUnusualOnly": query.get("unusual") == "true",
        "reason": reason if reason in REASON_LABELS and reason != LEGACY_UNUSUAL else "",
        "offset": max(parse_positive_int(query.get("offset")) or 0, 0),
    }


def build_audit_log_where(filters):
    clauses = []
    params = []

    def add(sql, value):
        params.append(value)
        clauses.append(sql.replace("?", f"${len(params)}"))

    if filters["tab"] == "access":
        clauses.append("audit_logs.action = 'view'")
    else:
        clauses.append("audit_logs.action <> 'view'")

    if filters["from"]:
        add("audit_logs.created_at >= ?", filters["from"])

    if filters["to"]:
        add("audit_logs.created_at < ?", filters["to"] + timedelta(days=1))

    if filters["search"]:
        add("audit_logs.person_name ILIKE ?", f"%{escape_like(filters['search'])}%")

    if filters["action"] and filters["tab"] == "activity":
        add("audit_logs.action = ?", filters["action"])

    if filters["area"]:
        add("audit_logs.table_name = ANY(?)", AREA_TABLES[filters["area"]])

    if filters["tableName"]:
        add("audit_logs.table_name = ?", filters["tableName"])

    if filters["rowId"]:
        add("audit_logs.row_id = ?", filters["rowId"])

    if filters["isUnusualOnly"]:
        clauses.append("audit_logs.is_unusual")

    if filters["reason"]:
        add("? = ANY(audit_logs.unusual_reasons)", filters["reason"])

    return " AND ".join(clauses), params


def summary_windows(now):
    today = now.astimezone(AUDIT_ZONE).replace(hour=0, minute=0, second=0, microsecond=0)

    return {"today": today, "week": today - timedelta(days=6)}
