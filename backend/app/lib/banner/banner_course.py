import re
from datetime import datetime

from app.lib.js_values import as_date


def _text(value):
    return "" if value is None else str(value).strip()


def _count(value):
    if value is None or _text(value) == "":
        return None

    return int(value)


def _date(value):
    if isinstance(value, datetime):
        return value.date()

    return value


def _course_code(row):
    code = " ".join(part for part in (row["subject_code"], row["course_number"]) if part)
    section = row["section_number"]

    return f"{code}-{section}" if code and section else code


def course_row(row):
    """A Banner section as a banner_course row."""
    return {
        "banner_id": _text(row.get("BANNER_ID")),
        "term_code": _text(row.get("TERM_CODE")),
        "crn": _text(row.get("CRN")),
        "term_description": _text(row.get("TERM_DESCRIPTION")),
        "start_date": _date(row.get("START_DATE")),
        "subject_code": _text(row.get("SUBJECT_CODE")),
        "course_number": _text(row.get("COURSE_NUMBER")),
        "section_number": _text(row.get("SECTION_NUMBER")),
        "course_title": _text(row.get("COURSE_TITLE")),
        "schedule_type": _text(row.get("SCHEDULE_TYPE")),
        "section_status": _text(row.get("SECTION_STATUS")),
        "enrollment": _count(row.get("ENROLLMENT")),
        "max_enrollment": _count(row.get("MAX_ENROLLMENT")),
        "is_primary_instructor": _text(row.get("IS_PRIMARY_INSTRUCTOR")).upper() == "Y",
    }


def course_rows(rows, banner_ids):
    """Sections for the people a pull sent, one per person and section; the view can
    repeat a section a person is assigned to.
    """
    courses = []
    seen = set()

    for row in rows:
        course = course_row(row)
        key = (course["banner_id"], course["term_code"], course["crn"])

        if course["banner_id"] not in banner_ids or not course["term_code"] or not course["crn"]:
            continue

        if key in seen:
            continue

        seen.add(key)
        courses.append(course)

    return courses


def to_course(row):
    """A stored banner_course row as the courses taught list shows it."""
    term_code = row["term_code"]
    crn = row["crn"]

    return {
        "id": f"{term_code}-{crn}",
        "termCode": term_code,
        "term": row["term_description"] or term_code,
        "crn": crn,
        "code": _course_code(row),
        "title": row["course_title"] or "",
        "scheduleType": row["schedule_type"] or "",
        "sectionStatus": row["section_status"] or "",
        "enrollment": row["enrollment"],
        "maxEnrollment": row["max_enrollment"],
        "isPrimaryInstructor": bool(row["is_primary_instructor"]),
    }


TERM_DESCRIPTION = re.compile(r"^(Fall|Spring) (\d{4})$")


def banner_term(row):
    """One stvterm row as an academic_term row, or None when it is not a plain fall or spring term."""
    description = _text(row.get("TERM_DESCRIPTION"))
    match = TERM_DESCRIPTION.match(description)
    starts_on = as_date(row.get("START_DATE"))
    ends_on = as_date(row.get("END_DATE"))
    term_code = _text(row.get("TERM_CODE"))

    if not match or not starts_on or not ends_on or not term_code or ends_on < starts_on:
        return None

    term = match.group(1).lower()
    year = int(match.group(2))

    return {
        "academic_year": year if term == "fall" else year - 1,
        "term": term,
        "term_code": term_code,
        "description": description,
        "starts_on": starts_on,
        "ends_on": ends_on,
    }


def academic_terms_from_rows(rows):
    """Usable terms, one per academic year and term. The lowest term code wins a tie."""
    terms = {}

    for row in sorted(rows or [], key=lambda item: _text(item.get("TERM_CODE"))):
        term = banner_term(row)

        if term is None:
            continue

        terms.setdefault((term["academic_year"], term["term"]), term)

    return sorted(terms.values(), key=lambda item: item["starts_on"])
