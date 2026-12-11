from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, possessive
from app.lib.audit.record_audit import record_audit
from app.lib.banner.banner_fields import field_label
from app.lib.people.faculty_record import record_changes
from app.lib.people.faculty_record_access import (
    load_record,
    record_faculty_id,
    require_record_admin,
    saved_base_year,
)
from app.lib.people.record_fields import RECORD_BANNER_COLUMNS
from app.lib.people.tenure_clock_preview import CLOCK_KEYS, tenure_clock_preview
from app.lib.table.table_format import person_name
from app.repositories.people.faculty_record_repository import (
    revert_record_column,
    save_record_fields,
)


async def handle_get_faculty_record(req):
    require_record_admin(req)
    _faculty, _built, record = await load_record(record_faculty_id(req))

    return {"status": 200, "json": record}


async def handle_post_faculty_record_preview(req):
    """The linked tenure clock values for an unsaved draft of the sheet."""
    require_record_admin(req)
    body = req.body if isinstance(req.body, dict) else {}
    raw_fields = body.get("fields")
    sent = raw_fields if isinstance(raw_fields, dict) else {}
    fields = {key: sent[key] for key in CLOCK_KEYS if isinstance(sent.get(key), str)}
    changed_key = body.get("changed") if isinstance(body.get("changed"), str) else ""
    faculty, _built, _record = await load_record(record_faculty_id(req))
    base_year = saved_base_year(faculty, {"fields": fields})

    return {"status": 200, "json": tenure_clock_preview(fields, changed_key, base_year)}


def _faculty_columns(changes):
    columns = list(changes["faculty"])

    if changes["hasTerminalDegree"] is not None:
        columns.append("has_terminal_degree")

    return sorted(columns)


async def handle_patch_faculty_record(req):
    acting = require_record_admin(req)
    faculty_id = record_faculty_id(req)
    faculty, built, record = await load_record(faculty_id)
    name = person_name(faculty.get("first_name"), faculty.get("last_name"))
    changes, error = record_changes(req.body, built, saved_base_year(faculty, req.body), record["values"])

    if changes is None:
        raise HttpError(400, error)

    await save_record_fields(faculty_id, changes, acting.get("staff_id"))
    await record_audit(req, {
        "action": "edit",
        "tableName": "faculty_record_field",
        "rowId": faculty_id,
        "summary": lambda actor: action_summary(actor, "edited", f"{possessive(name)} tenure record"),
        "details": {
            "fields": sorted([*changes["upserts"], *changes["deletes"]]),
            "facultyColumns": _faculty_columns(changes),
        },
    })
    _faculty, _built, updated = await load_record(faculty_id)

    return {"status": 200, "json": updated}


async def handle_post_faculty_record_revert(req):
    acting = require_record_admin(req)
    faculty_id = record_faculty_id(req)
    key = req.body.get("field") if isinstance(req.body, dict) else None

    if key not in RECORD_BANNER_COLUMNS:
        raise HttpError(400, "Only division, department, start date, track, rank, rank start date and tenure awarded come from Banner")

    faculty, _built, _record = await load_record(faculty_id)
    name = person_name(faculty.get("first_name"), faculty.get("last_name"))
    column = RECORD_BANNER_COLUMNS[key]
    target = f"{possessive(name)} {field_label(column).lower()} to the Banner value"

    await revert_record_column(faculty_id, column, acting.get("staff_id"))
    await record_audit(req, {
        "action": "edit",
        "tableName": "faculty",
        "rowId": faculty_id,
        "summary": lambda actor: action_summary(actor, "reverted", target),
        "details": {"field": key},
    })
    _faculty, _built, updated = await load_record(faculty_id)

    return {"status": 200, "json": updated}
