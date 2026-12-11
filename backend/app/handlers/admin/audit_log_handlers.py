from datetime import datetime, timezone

from app.lib.audit.audit_log import (
    PAGE_SIZE,
    build_audit_log_where,
    parse_audit_log_filters,
    summary_windows,
    to_audit_log_entry,
)
from app.lib.auth.acting import require_acting_admin
from app.repositories.admin.audit_log_repository import (
    count_audit_summary,
    find_audit_logs,
)


async def handle_get_audit_logs(req):
    require_acting_admin(req)

    filters = parse_audit_log_filters(req.query)
    where, params = build_audit_log_where(filters)
    logs = await find_audit_logs(where, params, PAGE_SIZE + 1, filters["offset"])
    has_more = len(logs) > PAGE_SIZE

    return {
        "status": 200,
        "json": {
            "items": [to_audit_log_entry(log) for log in logs[:PAGE_SIZE]],
            "nextOffset": filters["offset"] + PAGE_SIZE if has_more else None,
        },
    }


async def handle_get_audit_log_summary(req):
    require_acting_admin(req)

    windows = summary_windows(datetime.now(timezone.utc))

    return {"status": 200, "json": await count_audit_summary(windows["today"], windows["week"])}
