import re
from functools import cmp_to_key

from app.lib.auth.office_scope import office_scope_field
from app.lib.auth.roles import FET_ROLES

# A&T sees a packet once the FET forwards it; the Provost, President and Board once A&T forwards it.
PACKET_STAGE_FIELDS = {
    "atc": ("isFetForward", "isAtForward"),
    "provost": ("isAtForward",),
    "president": ("isAtForward",),
    "board_of_trustees": ("isAtForward",),
}


def unique_values(rows, key):
    seen = []

    for row in rows:
        value = row.get(key)

        if value and value not in seen:
            seen.append(value)

    return sorted(seen, key=str, reverse=True)


def _matches_search(row, search, search_keys):
    query = str(search).strip().lower()

    if not query:
        return True

    if search_keys is None:
        fields = [key for key in row.keys() if key not in ("id", "isNeedsAction", "isFinished")]
    else:
        fields = search_keys

    return any(query in str(row.get(key) or "").lower() for key in fields)


def _compare_values(left, right):
    left_text = "" if left is None else str(left)
    right_text = "" if right is None else str(right)

    def parts(value):
        return re.findall(r"\d+|\D+", value.casefold())

    left_parts = parts(left_text)
    right_parts = parts(right_text)

    for left_part, right_part in zip(left_parts, right_parts):
        if left_part.isdigit() and right_part.isdigit():
            difference = int(left_part) - int(right_part)

            if difference:
                return -1 if difference < 0 else 1
        elif left_part != right_part:
            return -1 if left_part < right_part else 1

    if len(left_parts) == len(right_parts):
        return 0

    return -1 if len(left_parts) < len(right_parts) else 1


def apply_table_filters(rows, query=None, options=None):
    query = query or {}
    options = options or {}
    search = query.get("search") or ""
    scope = query.get("scope") or "all"
    search_keys = options.get("searchKeys")
    select_keys = options.get("selectKeys") or []
    years = unique_values(rows, "year")
    skip_year = query.get("allYears") in ("true", True)
    requested_year = query.get("year")
    year = "" if skip_year else requested_year if requested_year in years else (years[0] if years else None)
    in_year = rows if skip_year or not year else [row for row in rows if row.get("year") == year]
    action_rows = [row for row in in_year if row.get("isNeedsAction")]
    finished_rows = [row for row in in_year if row.get("isFinished")]
    current_rows = [row for row in in_year if not row.get("isFinished")]

    if scope == "needs-action":
        scoped = action_rows
    elif scope == "finished":
        scoped = finished_rows
    elif scope == "current":
        scoped = current_rows
    else:
        scoped = in_year

    visible = []

    for row in scoped:
        if not _matches_search(row, search, search_keys):
            continue

        matches_select = True

        for key in select_keys:
            if not query.get(key):
                continue

            if row.get(key) != query.get(key):
                matches_select = False
                break

        if matches_select:
            visible.append(row)

    if query.get("sort"):
        direction = -1 if query.get("dir") == "desc" else 1

        visible.sort(
            key=cmp_to_key(
                lambda left, right: direction * _compare_values(left.get(query.get("sort")), right.get(query.get("sort")))
            )
        )

    facets = {}

    for key in select_keys:
        facets[key] = sorted(unique_values(rows, key), key=str)

    return {
        "rows": visible,
        "allCount": len(in_year),
        "needsActionCount": len(action_rows),
        "currentCount": len(current_rows),
        "finishedCount": len(finished_rows),
        "year": "" if year is None else year,
        "years": years,
        **facets,
    }


def table_viewer(acting, faculty=None, served_ids=None):
    """What apply_viewer_scope needs to know about the person asking.
    faculty is their faculty record; served_ids are the reviews (or faculty) they serve on as FET."""
    faculty = faculty or {}

    return {
        "roleName": acting.get("role_name") or "",
        "isAdmin": bool(acting.get("is_admin")),
        "facultyId": acting.get("faculty_id"),
        "department": faculty.get("department"),
        "division": faculty.get("division"),
        "servedIds": set(served_ids or ()),
    }


# Deny by default: a role without a rule here sees only its own rows.
# owner_key names the row field holding the faculty member the row is about.
def apply_viewer_scope(rows, viewer, owner_key="facultyId"):
    viewer = viewer or {}
    role_name = viewer.get("roleName")

    if role_name == "admin":
        return rows

    field = office_scope_field(role_name)

    if field is not None:
        return _rows_in_office(rows, field, viewer.get(field))

    if role_name in FET_ROLES:
        return _rows_served(rows, viewer)

    if role_name in PACKET_STAGE_FIELDS:
        return _rows_with_packet(rows, PACKET_STAGE_FIELDS[role_name])

    return _own_rows(rows, viewer.get("facultyId"), owner_key)


def _rows_in_office(rows, field, scope):
    if not scope:
        return []

    return [row for row in rows if row.get(field) == scope]


# An admin keeps admin access in their own FET role, so no access window applies to them.
def _rows_served(rows, viewer):
    if viewer.get("isAdmin"):
        return rows

    served_ids = viewer.get("servedIds") or set()

    return [row for row in rows if row.get("id") in served_ids]


# Faculty rows carry no packet, so these roles see no faculty rows.
def _rows_with_packet(rows, stage_fields):
    return [row for row in rows if any(row.get(key) for key in stage_fields)]


def _own_rows(rows, faculty_id, owner_key):
    if faculty_id is None:
        return []

    return [row for row in rows if row.get(owner_key) == str(faculty_id)]


# Leaves out the viewer's own row, for lists where they act on other faculty.
def without_viewer(rows, faculty_id, id_key):
    if faculty_id is None:
        return rows

    return [row for row in rows if row.get(id_key) != str(faculty_id)]
