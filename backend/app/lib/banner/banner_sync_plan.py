"""Decides what a Banner pull flags for review. Nothing here writes to the database:
the plan lists the last Banner value of every field and the conflicts to open.
"""

from app.lib.banner.banner_fields import CHAIR, DEAN, FACULTY_FIELDS, comparable

ROW_KEYS = ("banner_id", "department_code", "job_title", *FACULTY_FIELDS)


def should_flag(ours, banner, acknowledged):
    """A decision on a Banner value holds until Banner sends a different value."""
    return ours != banner and banner != acknowledged


def banner_values(person):
    offices = person.get("offices") or set()
    values = {field: comparable(field, person.get(field)) for field in FACULTY_FIELDS}
    values[CHAIR] = comparable(CHAIR, person.get("department")) if CHAIR in offices else ""
    values[DEAN] = comparable(DEAN, person.get("division")) if DEAN in offices else ""

    return values


def our_values(row, offices):
    values = {field: comparable(field, row.get(field)) for field in FACULTY_FIELDS}
    values[CHAIR] = offices.get(CHAIR, "")
    values[DEAN] = offices.get(DEAN, "")

    return values


def office_values_by_faculty(office_rows):
    """Open offices as {faculty_id: {department_chair: 'A; B', division_dean: 'X'}}."""
    held: dict[int, dict[str, list[str]]] = {}

    for row in office_rows:
        place = row["department"] if row["office"] == CHAIR else row["division"]
        offices = held.setdefault(row["faculty_id"], {CHAIR: [], DEAN: []})
        offices[row["office"]].append(comparable(row["office"], place))

    return {
        faculty_id: {office: "; ".join(sorted(places)) for office, places in offices.items()}
        for faculty_id, offices in held.items()
    }


def stored_banner_row(person):
    """The pulled record kept on a new-person conflict, as JSON-safe text."""
    row: dict[str, str | list[str]] = {key: comparable(key, person.get(key)) for key in ROW_KEYS}
    row["offices"] = sorted(person.get("offices") or [])

    return row


def person_from_stored_row(row):
    return {**row, "offices": set(row.get("offices") or [])}


def _count(counts, reason):
    counts[reason] = counts.get(reason, 0) + 1


def _count_office_skips(person, skipped):
    offices = person.get("offices") or set()

    if CHAIR in offices and not person.get("department"):
        _count(skipped, "Chair has no department")

    if DEAN in offices and not person.get("division"):
        _count(skipped, "Dean's department has no school")


def _conflict(kind, person, faculty_id=None, field="", ours=None, banner=None, row=None):
    return {
        "kind": kind,
        "banner_id": person["banner_id"],
        "faculty_id": faculty_id,
        "field": field,
        "our_value": ours,
        "banner_value": banner,
        "banner_row": row,
    }


def _plan_matched(person, row, known, plan):
    faculty_id = row["id"]
    banner = banner_values(person)
    ours = our_values(row, known["offices_by_faculty"].get(faculty_id, {}))
    acknowledged = known["acknowledged_by_faculty"].get(faculty_id, {})
    flagged = 0

    for field, value in banner.items():
        plan["sync_rows"].append((faculty_id, field, value))

        if should_flag(ours[field], value, acknowledged.get(field)):
            kind = "field" if field in FACULTY_FIELDS else "office"
            plan["conflicts"].append(_conflict(kind, person, faculty_id, field, ours[field], value))
            flagged += 1

    plan["matched_ids"].append(faculty_id)
    plan["job_titles"].append(person.get("job_title") or None)
    plan["counts"]["matched"] += 1
    plan["counts"]["flaggedFields"] += flagged

    if flagged == 0:
        plan["counts"]["unchanged"] += 1


def _plan_unmatched(person, known, plan):
    if person["banner_id"] in known["ignored_banner_ids"]:
        plan["counts"]["ignored"] += 1
        return

    row = stored_banner_row(person)
    owner_id = known["faculty_id_by_email"].get(row["email"])

    if owner_id is not None:
        plan["conflicts"].append(
            _conflict("email_collision", person, owner_id, ours=None, banner=row["email"], row=row)
        )
        plan["counts"]["emailCollisions"] += 1
        return

    plan["conflicts"].append(_conflict("new_person", person, row=row))
    plan["counts"]["newPeople"] += 1


def _decided_at(known, faculty_id, kind, resolution):
    return known.get("departure_decisions", {}).get(faculty_id, {}).get((kind, resolution))


def _is_departure_kept(row, known):
    """Still here was chosen after the person was last seen in Banner."""
    kept_at = _decided_at(known, row["id"], "departed", "keep_ours")

    return kept_at is not None and (row.get("banner_synced_at") is None or kept_at > row["banner_synced_at"])


def _is_return_kept(row, known):
    """Keep as left was chosen after they were marked as left."""
    kept_at = _decided_at(known, row["id"], "returned", "keep_ours")
    left_at = _decided_at(known, row["id"], "departed", "mark_left")

    return kept_at is not None and (left_at is None or kept_at > left_at)


def departure_kind(row, pulled_ids, known):
    """'departed' for someone Banner used to send and no longer does, 'returned' for
    someone marked as left who is back, else None. Only people a pull once matched can
    depart, so records Banner never sent are left alone.
    """
    is_pulled = row["banner_id"] in pulled_ids

    if row.get("left_on") is None and not is_pulled and row.get("banner_synced_at") is not None:
        return None if _is_departure_kept(row, known) else "departed"

    if row.get("left_on") is not None and is_pulled:
        return None if _is_return_kept(row, known) else "returned"

    return None


def _plan_departures(pulled_ids, known, plan):
    """An empty pull is more likely a Banner problem than everyone leaving, so it flags nobody."""
    if not pulled_ids:
        return

    for row in known["faculty_by_banner_id"].values():
        kind = departure_kind(row, pulled_ids, known)

        if kind:
            person = {"banner_id": row["banner_id"]}
            plan["conflicts"].append(_conflict(kind, person, row["id"]))
            plan["counts"][kind] += 1


def plan_sync(people, known, pulled_ids=None):
    """known holds faculty_by_banner_id, faculty_id_by_email, offices_by_faculty,
    acknowledged_by_faculty ({faculty_id: {field: value}}), ignored_banner_ids and
    departure_decisions ({faculty_id: {(kind, resolution): resolved_at}}).

    pulled_ids is every Banner ID a full pull returned, skipped people included. Only a
    full pull passes it: who departed can only be told from the whole list.
    """
    plan = {
        "sync_rows": [],
        "conflicts": [],
        "matched_ids": [],
        "job_titles": [],
        "seen_banner_ids": [],
        "office_skipped": {},
        "counts": {
            "matched": 0,
            "unchanged": 0,
            "flaggedFields": 0,
            "newPeople": 0,
            "emailCollisions": 0,
            "ignored": 0,
            "departed": 0,
            "returned": 0,
        },
    }

    for person in people:
        if person["banner_id"] in plan["seen_banner_ids"]:
            continue

        plan["seen_banner_ids"].append(person["banner_id"])
        _count_office_skips(person, plan["office_skipped"])
        row = known["faculty_by_banner_id"].get(person["banner_id"])

        if row is None:
            _plan_unmatched(person, known, plan)
        else:
            _plan_matched(person, row, known, plan)

    if pulled_ids is not None:
        _plan_departures(pulled_ids, known, plan)

    return plan
