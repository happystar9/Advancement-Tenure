from datetime import datetime

from app.lib.people.tenure_status import INELIGIBLE, ON_TRACK, TENURED, is_tenure_line

REQUIRED_FIELDS = ("banner_id", "first_name", "last_name", "email")
FIELD_LIMITS = {
    "banner_id": 30,
    "badger_id": 16,
    "first_name": 60,
    "last_name": 60,
    "email": 148,
    "department": 148,
    "division": 148,
    "rank": 30,
    "employee_class": 60,
}
JOB_TITLE_LIMIT = 148


def _text(value):
    return "" if value is None else str(value).strip()


def _date(value):
    if isinstance(value, datetime):
        return value.date()

    return value


def _is_yes(value):
    return _text(value).upper() == "Y"


def tenure_status_from_banner(value):
    text = _text(value).lower()

    for status in (TENURED, ON_TRACK, INELIGIBLE):
        if text == status.lower():
            return status

    return None


def banner_offices(row):
    """The Banner query flags chairs and deans from their job titles."""
    offices = set()

    if _is_yes(row.get("IS_CHAIR")):
        offices.add("department_chair")

    if _is_yes(row.get("IS_DEAN")):
        offices.add("division_dean")

    return offices


def banner_person(row, divisions):
    """divisions maps a Banner department code to its school. The Banner ID is also
    the Badger ID that ID photos are looked up by.
    """
    banner_id = _text(row.get("BANNER_ID"))
    department_code = _text(row.get("DEPARTMENT_CODE")) or None
    tenure_status = tenure_status_from_banner(row.get("TENURE_STATUS"))

    return {
        "banner_id": banner_id,
        "badger_id": banner_id,
        "first_name": _text(row.get("FIRST_NAME")),
        "last_name": _text(row.get("LAST_NAME")),
        "email": _text(row.get("COLLEGE_EMAIL")).lower(),
        "department_code": department_code,
        "department": _text(row.get("DEPARTMENT")) or None,
        "division": divisions.get(department_code),
        "rank": _text(row.get("RANK")) or None,
        "tenure_status": tenure_status,
        "first_hire_date": _date(row.get("FIRST_HIRE_DATE")),
        "rank_started_on": _date(row.get("RANK_START_DATE")),
        "tenure_awarded_on": _date(row.get("TENURE_DATE")) if tenure_status == TENURED else None,
        "employee_class": _text(row.get("EMPLOYEE_CLASS")) or None,
        "job_title": _text(row.get("PRIMARY_JOB_TITLE"))[:JOB_TITLE_LIMIT] or None,
        "offices": banner_offices(row),
        "has_taught_recently": _is_yes(row.get("HAS_TAUGHT_RECENTLY")),
    }


def skip_reason(person):
    """Only teachers come in: tenure-line faculty, chairs and deans always, and anyone
    else (adjuncts, no tenure status) when they taught a section in the last year.
    """
    is_teacher = is_tenure_line(person["tenure_status"]) or person["has_taught_recently"]

    if not person["offices"] and not is_teacher:
        return "Has not taught in the last year"

    for field in REQUIRED_FIELDS:
        if not person[field]:
            return f"Missing {field.replace('_', ' ')}"

    for field, limit in FIELD_LIMITS.items():
        if len(person[field] or "") > limit:
            return f"{field.replace('_', ' ').capitalize()} is too long"

    return None


def pulled_banner_ids(rows):
    """Every Banner ID a pull returned, skipped people included: someone skipped is
    still in Banner, so they have not departed."""
    return {banner_id for banner_id in (_text(row.get("BANNER_ID")) for row in rows) if banner_id}


def people_to_sync(rows, divisions):
    people = []
    skipped = {}

    for row in rows:
        person = banner_person(row, divisions)
        reason = skip_reason(person)

        if reason:
            skipped[reason] = skipped.get(reason, 0) + 1
        else:
            people.append(person)

    return people, skipped
