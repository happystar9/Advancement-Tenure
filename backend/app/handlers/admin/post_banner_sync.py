from app.errors import HttpError
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import require_acting_admin
from app.lib.banner.banner_sync import (
    MANUAL,
    banner_sync_lock,
    pull_banner,
    sync_summary,
)

BUSY_MESSAGE = "A Banner pull is already running. Try again in a few minutes."


async def handle_post_banner_sync(req):
    require_acting_admin(req)

    async with banner_sync_lock() as is_locked:
        if not is_locked:
            raise HttpError(409, BUSY_MESSAGE)

        result = await pull_banner(MANUAL)

    await record_audit(req, {
        "action": "sync",
        "tableName": "faculty",
        "summary": sync_summary(result),
        "details": result,
    })

    return {"status": 200, "json": result}
