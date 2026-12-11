from datetime import datetime, timezone

from app.lib.admin.storage_audit import compute_discrepancies
from app.lib.auth.acting import require_acting_admin
from app.lib.docs.file_store import list_files
from app.repositories.dossiers.dossier_lookup import find_all_file_paths


async def handle_get_storage_audit(req):
    require_acting_admin(req)
    db_rows = await find_all_file_paths()
    disk_files = await list_files()
    result = compute_discrepancies(db_rows, disk_files)
    missing_files = result["missingFiles"]
    orphan_files = result["orphanFiles"]

    return {
        "status": 200,
        "json": {
            "isHealthy": len(missing_files) == 0 and len(orphan_files) == 0,
            "checkedAt": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace(
                "+00:00", "Z"
            ),
            "missingFiles": missing_files,
            "orphanFiles": orphan_files,
        },
    }
