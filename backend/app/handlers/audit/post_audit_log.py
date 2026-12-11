from app.errors import HttpError
from app.lib.audit.page_view import (
    normalize_page_path,
    normalize_tab_label,
    page_view_entry,
    page_view_kind,
)
from app.lib.audit.record_audit import record_audit


async def handle_post_audit_log(req):
    body = req.body if isinstance(req.body, dict) else None
    path = normalize_page_path(body.get("path") if body else None)
    kind = page_view_kind(body.get("kind") if body else None)

    if not path:
        raise HttpError(400, "Path is required")

    await record_audit(
        req,
        page_view_entry(kind, path, normalize_tab_label(body.get("label") if body else None)),
    )

    return {"status": 201, "json": {"recorded": True}}
