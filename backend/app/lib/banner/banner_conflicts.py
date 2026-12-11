from app.lib.banner.banner_fields import field_label, field_type
from app.lib.js_values import to_iso_date, to_iso_timestamp
from app.lib.table.table_format import person_name


def _banner_name(row):
    banner_row = row.get("banner_row") or {}

    return person_name(banner_row.get("first_name"), banner_row.get("last_name"))


def conflict_view(row):
    """One conflict as the admin page reads it."""
    has_our_name = bool(row.get("first_name") or row.get("last_name"))
    banner_name = _banner_name(row)
    our_name = person_name(row.get("first_name"), row.get("last_name")) if has_our_name else ""
    field = row.get("field") or ""

    return {
        "id": row["id"],
        "kind": row["kind"],
        "bannerId": row["banner_id"],
        "facultyId": row.get("faculty_id"),
        "field": field,
        "label": field_label(field) if field else "",
        "valueType": field_type(field),
        "ourValue": row.get("our_value") or "",
        "bannerValue": row.get("banner_value") or "",
        "personName": our_name or banner_name,
        "bannerName": banner_name if row.get("banner_row") else "",
        "existingEmail": row.get("email") or "",
        "leftOn": to_iso_date(row.get("left_on")),
        "tenureStatus": row.get("tenure_status") or "",
        "bannerRow": row.get("banner_row"),
        "detectedAt": to_iso_timestamp(row.get("detected_at")),
    }


def conflict_list(rows):
    views = [conflict_view(row) for row in rows]

    return sorted(views, key=lambda view: (view["personName"].lower(), view["bannerId"], view["label"]))


USE_BANNER = "use_banner"
KEEP_OURS = "keep_ours"
ADD = "add"
SAME_PERSON = "same_person"
IGNORE = "ignore"
RESTORE = "restore"
MARK_LEFT = "mark_left"
MARK_RETURNED = "mark_returned"
MAX_IDS = 500

CHOICES_BY_KIND = {
    "field": {USE_BANNER, KEEP_OURS},
    "office": {USE_BANNER, KEEP_OURS},
    "new_person": {ADD, IGNORE},
    "email_collision": {SAME_PERSON, IGNORE},
    "departed": {MARK_LEFT, KEEP_OURS},
    "returned": {MARK_RETURNED, KEEP_OURS},
}

ALL_CHOICES = {RESTORE}.union(*CHOICES_BY_KIND.values())


def _positive_ids(values):
    if not isinstance(values, list):
        return None

    ids = []

    for value in values:
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            return None

        if value not in ids:
            ids.append(value)

    return ids


def parse_resolve_body(body):
    """Returns (ids, choice, error)."""
    if not isinstance(body, dict):
        return None, None, "Send ids and a choice"

    ids = _positive_ids(body.get("ids"))
    choice = body.get("choice")

    if not ids:
        return None, None, "ids must be a non-empty list of conflict ids"

    if len(ids) > MAX_IDS:
        return None, None, f"Resolve at most {MAX_IDS} conflicts at once"

    if choice not in ALL_CHOICES:
        return None, None, "Unknown choice"

    return ids, choice, None


def choice_error(conflict, choice):
    """Why this choice cannot apply to this conflict, or None."""
    is_ignored = conflict["status"] == "resolved" and conflict["resolution"] == "ignored"

    if choice == RESTORE:
        return None if is_ignored else "Only an ignored person can be restored"

    if conflict["status"] != "open":
        return "This conflict is already resolved"

    if choice not in CHOICES_BY_KIND.get(conflict["kind"], set()):
        return "That choice does not apply to this conflict"

    return None


def resolution_for(choice):
    return "ignored" if choice == IGNORE else choice
