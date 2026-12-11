from datetime import datetime, timezone

from app.lib.js_values import parse_js_date, to_iso_date
from app.lib.people.ranks import (
    ASSISTANT_PROFESSOR,
    ASSOCIATE_PROFESSOR,
    INSTRUCTOR,
    PROFESSOR,
    clean_rank,
)
from app.lib.people.record_fields import (
    ELIGIBLE_KEY,
    RECORD_BANNER_COLUMNS,
    REDUCTION_KEY,
    SHEET_FORMAT_KEYS,
    banner_column_error,
    clean_reduction,
    date_range_error,
    is_banner_record_key,
    reduction_from_eligible,
    sheet_format_error,
)
from app.lib.people.review_clock import clock_fall_year
from app.lib.people.tenure_status import is_tenure_track, is_tenured
from app.lib.semester_sequence import academic_year_start
from app.lib.table.table_format import format_label

MIN_YEAR_ROWS = 15
TENURE_ELIGIBLE_YEARS = 6
MAX_VALUE_LENGTH = 2000
NOTE_PREFIX = "note:"
TERMINAL_DEGREE_KEY = "terminalDegree"
YES = "Yes"
NO = "No"

RANK_KEYS = {
    INSTRUCTOR: "rankInstructor",
    ASSISTANT_PROFESSOR: "rankAssistant",
    ASSOCIATE_PROFESSOR: "rankAssociate",
    PROFESSOR: "rankProfessor",
}
RANK_ORDER = [INSTRUCTOR, ASSISTANT_PROFESSOR, ASSOCIATE_PROFESSOR, PROFESSOR]

FIELD_KEYS = (
    "division",
    "department",
    "hired",
    "rank",
    "rankStartedOn",
    "track",
    TERMINAL_DEGREE_KEY,
    "education",
    *RANK_KEYS.values(),
    "tenureAwarded",
    *SHEET_FORMAT_KEYS,
)

ADVANCEMENT_TYPES = ("advancement", "advancement_+_tenure", "advancement_+_interim")

# Offsets from the first academic year, matching Academic Affairs' paper sheet.
PROJECTED_MILESTONES = {
    2: "Interim/advancement",
    5: "Final Tenure",
    8: "Advancement",
    11: "Post-tenure review",
}


def note_key(year_label):
    return f"{NOTE_PREFIX}{year_label}"


def year_of(value):
    parsed = parse_js_date(value)

    return str(parsed.year) if parsed else ""


def academic_start_year(value):
    """Spring hires follow the same clock as the fall hire that year."""
    parsed = parse_js_date(value)

    if parsed is None:
        return None

    return parsed.year if parsed.month >= 3 else parsed.year - 1


def year_labels(first_hire_date, today=None):
    current = today or datetime.now(timezone.utc)
    current_start = academic_year_start(current.year, current.month)
    start = academic_start_year(first_hire_date) or current_start
    last = max(start + MIN_YEAR_ROWS - 1, current_start + 1)

    return [f"{year}-{year + 1}" for year in range(start, last + 1)]


def _is_approved(review):
    return review.get("bot_approve") is True or review.get("pres_approve") is True


def _rank_years(faculty, reviews):
    years = {}
    rank = clean_rank(faculty.get("rank"))
    approved = sorted(
        (review for review in reviews if review["type"] in ADVANCEMENT_TYPES and _is_approved(review)),
        key=lambda review: str(review.get("date_started") or ""),
    )

    for review in approved:
        target = clean_rank(review.get("target_rank"))
        start = academic_start_year(review.get("date_started"))

        if target in RANK_KEYS and start is not None:
            years[RANK_KEYS[target]] = str(start + 1)

    if rank in RANK_KEYS:
        years[RANK_KEYS[rank]] = year_of(faculty.get("rank_started_on") or faculty.get("first_hire_date"))

    first_target = clean_rank(approved[0].get("target_rank")) if approved else ""

    if first_target in RANK_ORDER and RANK_ORDER.index(first_target) > 0:
        hire_rank = RANK_ORDER[RANK_ORDER.index(first_target) - 1]
        years.setdefault(RANK_KEYS[hire_rank], year_of(faculty.get("first_hire_date")))

    return years


def tenure_base_year(faculty):
    """Clock start year + 6 for faculty on the tenure clock, before any reduction; None otherwise.
    The clock starts at the first fall on or after the hire date."""
    start = clock_fall_year(faculty.get("first_hire_date"))
    status = faculty.get("tenure_status")

    if start is None or not (is_tenure_track(status) or is_tenured(status)):
        return None

    return start + TENURE_ELIGIBLE_YEARS


def built_fields(faculty, reviews):
    base_year = tenure_base_year(faculty)
    fields = {key: "" for key in FIELD_KEYS}
    fields.update({
        "division": faculty.get("division") or "",
        "department": faculty.get("department") or "",
        "hired": to_iso_date(faculty.get("first_hire_date")) or "",
        "rank": faculty.get("rank") or "",
        "rankStartedOn": to_iso_date(faculty.get("rank_started_on")) or "",
        "track": faculty.get("tenure_status") or "",
        TERMINAL_DEGREE_KEY: YES if faculty.get("has_terminal_degree") else NO,
        ELIGIBLE_KEY: "" if base_year is None else str(base_year),
        "tenureAwarded": to_iso_date(faculty.get("tenure_awarded_on")) or "",
    })
    fields.update(_rank_years(faculty, reviews))

    return fields


def _review_notes(reviews):
    notes = {}

    for review in reviews:
        start = academic_start_year(review.get("date_started"))

        if review["type"] == "annual" or start is None:
            continue

        label = f"{start}-{start + 1}"
        notes[label] = [*notes.get(label, []), format_label(review["type"])]

    return {label: "; ".join(names) for label, names in notes.items()}


def built_notes(faculty, reviews, labels):
    notes = _review_notes(reviews)
    status = faculty.get("tenure_status")
    is_on_tenure_clock = is_tenure_track(status) or is_tenured(status)
    built = {}

    for index, label in enumerate(labels):
        projected = PROJECTED_MILESTONES.get(index, "") if is_on_tenure_clock else ""
        built[note_key(label)] = notes.get(label) or projected

    return built


def _is_faculty_column_key(key):
    return is_banner_record_key(key) or key == TERMINAL_DEGREE_KEY


def record_values(built, overrides):
    """Faculty-column fields always show the faculty row; the rest show any admin edit."""
    return {
        key: value if _is_faculty_column_key(key) else overrides.get(key, value)
        for key, value in built.items()
    }


def _banner_change(key, text, built, faculty):
    text = text or ""
    error = banner_column_error(key, text)

    if error:
        return error

    if text != built[key]:
        faculty[RECORD_BANNER_COLUMNS[key]] = text

    return None


def _terminal_degree_change(text, built):
    """(new has_terminal_degree or None when unchanged, error)."""
    if text not in (YES, NO):
        return None, f"{TERMINAL_DEGREE_KEY} must be {YES} or {NO}"

    if text == built[TERMINAL_DEGREE_KEY]:
        return None, None

    return text == YES, None


def _sheet_change(key, text, built, changes):
    """Record a sheet-only value as an upsert, or a delete when it matches the built value."""
    sheet_text = clean_reduction(text) if key == REDUCTION_KEY and text is not None else text
    error = sheet_format_error(key, sheet_text)

    if error:
        return error

    if sheet_text is None or sheet_text == built[key]:
        changes["deletes"].append(key)
    else:
        changes["upserts"][key] = sheet_text

    return None


def _eligible_reduction(fields, base_year):
    """(reduction implied by a hand-entered eligibility year or None, error)."""
    if ELIGIBLE_KEY not in fields or base_year is None:
        return None, None

    reduction, error = reduction_from_eligible((fields[ELIGIBLE_KEY] or "").strip(), base_year)

    if error:
        return None, error

    if REDUCTION_KEY in fields and clean_reduction(fields[REDUCTION_KEY]) != reduction:
        return None, f"{ELIGIBLE_KEY} and {REDUCTION_KEY} disagree"

    return reduction, None


def _apply_eligible_reduction(reduction, changes):
    """An eligibility edit is saved as the reduction it implies, so the two never drift."""
    changes["upserts"].pop(REDUCTION_KEY, None)
    changes["deletes"] = [key for key in changes["deletes"] if key != REDUCTION_KEY]

    if reduction:
        changes["upserts"][REDUCTION_KEY] = reduction
    else:
        changes["deletes"].append(REDUCTION_KEY)

    changes["deletes"].append(ELIGIBLE_KEY)


def _field_error(key, value, built):
    if key not in built:
        return f"Unknown record field: {key}"

    if value is not None and not isinstance(value, str):
        return f"{key} must be text or null"

    if value is not None and len(value.strip()) > MAX_VALUE_LENGTH:
        return f"{key} is longer than {MAX_VALUE_LENGTH} characters"

    return None


def _field_changes(fields, built, base_year):
    """(upserts, deletes, faculty columns and terminal degree for each sent field, error)."""
    changes = {"upserts": {}, "deletes": [], "faculty": {}, "hasTerminalDegree": None}

    for key, value in fields.items():
        error = _field_error(key, value, built)

        if error:
            return None, error

        text = None if value is None else value.strip()

        if key == TERMINAL_DEGREE_KEY:
            changes["hasTerminalDegree"], error = _terminal_degree_change(text, built)
        elif is_banner_record_key(key):
            error = _banner_change(key, text, built, changes["faculty"])
        elif key != ELIGIBLE_KEY or base_year is None:
            error = _sheet_change(key, text, built, changes)

        if error:
            return None, error

    return changes, None


def _clock_and_range_error(fields, changes, base_year, current):
    reduction, error = _eligible_reduction(fields, base_year)

    if error:
        return error

    if reduction is not None:
        _apply_eligible_reduction(reduction, changes)

    after = {**(current or {}), **{key: "" for key in changes["deletes"]}, **changes["upserts"]}

    return date_range_error(after)


def record_changes(body, built, base_year=None, current=None):
    """Map a PATCH body to sheet upserts and deletes plus faculty column changes.
    A sheet value equal to the built one clears the edit. Terminal degree is set
    only here, never by Banner, so it is not marked custom. For faculty on the
    tenure clock (base_year set), eligibility is stored as its reduction.
    """
    fields = body.get("fields") if isinstance(body, dict) else None

    if not isinstance(fields, dict) or not fields:
        return None, "fields must be a non-empty object"

    changes, error = _field_changes(fields, built, base_year)

    if changes is None:
        return None, error

    error = _clock_and_range_error(fields, changes, base_year, current)

    if error:
        return None, error

    return changes, None
