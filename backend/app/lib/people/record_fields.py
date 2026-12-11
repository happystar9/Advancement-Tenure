"""Tenure record fields that are faculty columns Banner also sends. Editing one on the
record sheet changes the faculty row and marks the field custom.

Tenure record fields kept only on the sheet that have a fixed format: the tenure
clock (eligibility year and reduction), leave and sabbatical ranges, and the
retire/left date."""

import re
from datetime import date

from app.lib.banner.banner_fields import DATE, FACULTY_FIELDS
from app.lib.banner.banner_person import FIELD_LIMITS
from app.lib.people.ranks import RANKS
from app.lib.people.tenure_status import TENURE_STATUSES

RECORD_BANNER_COLUMNS = {
    "division": "division",
    "department": "department",
    "hired": "first_hire_date",
    "tenureAwarded": "tenure_awarded_on",
    "rank": "rank",
    "rankStartedOn": "rank_started_on",
    "track": "tenure_status",
}

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_banner_record_key(key):
    return key in RECORD_BANNER_COLUMNS


def is_valid_date(text):
    if not ISO_DATE.match(text):
        return False

    try:
        date.fromisoformat(text)
    except ValueError:
        return False

    return True


def banner_column_error(key, text):
    """Why this record value cannot be saved to its faculty column, or None."""
    column = RECORD_BANNER_COLUMNS[key]

    if FACULTY_FIELDS[column]["type"] == DATE:
        return None if not text or is_valid_date(text) else f"{key} must be a date (YYYY-MM-DD)"

    if column == "rank" and text and text not in RANKS:
        return f"{key} must be one of: {', '.join(RANKS)}"

    if column == "tenure_status" and text and text not in TENURE_STATUSES:
        return f"{key} must be one of: {', '.join(TENURE_STATUSES)}"

    limit = FIELD_LIMITS.get(column)

    if limit and len(text) > limit:
        return f"{key} is longer than {limit} characters"

    return None


def custom_record_keys(custom_columns):
    return sorted(key for key, column in RECORD_BANNER_COLUMNS.items() if column in custom_columns)


def custom_banner_values(custom_columns, banner_values):
    """Last value Banner sent for each custom record field, so a revert can be confirmed first."""
    return {
        key: banner_values.get(column)
        for key, column in RECORD_BANNER_COLUMNS.items()
        if column in custom_columns
    }


ELIGIBLE_KEY = "tenureEligible"
REDUCTION_KEY = "tenureReduction"
MAX_REDUCTION = 5
DATE_RANGES = (("leaveStart", "leaveEnd"), ("sabbaticalStart", "sabbaticalEnd"))
DATE_KEYS = (*(key for pair in DATE_RANGES for key in pair), "retiredOn")
SHEET_FORMAT_KEYS = (ELIGIBLE_KEY, REDUCTION_KEY, *DATE_KEYS)

YEAR = re.compile(r"^\d{4}$")


def clean_reduction(text):
    """Reduction text as stored: blank for none, otherwise a whole number of years."""
    text = (text or "").strip()

    return "" if text in ("", "0") else text


def reduction_error(text):
    if text and not (text.isdigit() and int(text) <= MAX_REDUCTION):
        return f"{REDUCTION_KEY} must be a whole number of years from 0 to {MAX_REDUCTION}"

    return None


def eligible_year(base_year, reduction_text):
    if base_year is None:
        return ""

    reduction = clean_reduction(reduction_text)
    years = 0 if reduction_error(reduction) or not reduction else int(reduction)

    return str(base_year - years)


def reduction_from_eligible(text, base_year):
    """(reduction text, error) for a hand-entered eligibility year. Blank resets the clock."""
    if not text:
        return "", None

    if not YEAR.match(text):
        return None, f"{ELIGIBLE_KEY} must be a four-digit year"

    reduction = base_year - int(text)

    if not 0 <= reduction <= MAX_REDUCTION:
        return None, f"{ELIGIBLE_KEY} must be between {base_year - MAX_REDUCTION} and {base_year}"

    return clean_reduction(str(reduction)), None


def sheet_format_error(key, text):
    """Why this sheet value has the wrong format, or None."""
    if not text:
        return None

    if key in DATE_KEYS and not is_valid_date(text):
        return f"{key} must be a date (YYYY-MM-DD)"

    if key == REDUCTION_KEY:
        return reduction_error(text)

    if key == ELIGIBLE_KEY and not YEAR.match(text):
        return f"{ELIGIBLE_KEY} must be a four-digit year"

    return None


def date_range_error(values):
    for start_key, end_key in DATE_RANGES:
        start = values.get(start_key) or ""
        end = values.get(end_key) or ""

        if start and end and end < start:
            return f"{end_key} must be on or after {start_key}"

    return None


def with_tenure_clock(values, base_year):
    """Eligibility always follows start date + 6 years minus the reduction."""
    if base_year is None:
        return values

    return {**values, ELIGIBLE_KEY: eligible_year(base_year, values.get(REDUCTION_KEY))}
