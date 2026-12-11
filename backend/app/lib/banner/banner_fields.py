from datetime import date, datetime

TEXT = "text"
DATE = "date"
CHAIR = "department_chair"
DEAN = "division_dean"

# Faculty columns a Banner pull compares. first_hire_date is the start date
# (Banner PEBEMPL current hire date, not the original first hire date).
FACULTY_FIELDS = {
    "first_name": {"label": "First name", "type": TEXT},
    "last_name": {"label": "Last name", "type": TEXT},
    "email": {"label": "Email", "type": TEXT},
    "department": {"label": "Department", "type": TEXT},
    "division": {"label": "Division", "type": TEXT},
    "rank": {"label": "Rank", "type": TEXT},
    "tenure_status": {"label": "Tenure status", "type": TEXT},
    "first_hire_date": {"label": "Start date", "type": DATE},
    "rank_started_on": {"label": "Rank start date", "type": DATE},
    "tenure_awarded_on": {"label": "Tenure awarded", "type": DATE},
    "employee_class": {"label": "Employee class", "type": TEXT},
}

# Office fields hold the department (chair) or division (dean) the person holds.
OFFICE_FIELDS = {
    CHAIR: {"label": "Department chair", "type": TEXT},
    DEAN: {"label": "Dean", "type": TEXT},
}

ALL_FIELDS = {**FACULTY_FIELDS, **OFFICE_FIELDS}


def comparable(field, value):
    """Normalized text both sides are compared as: '' for blank, dates as YYYY-MM-DD."""
    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    text = str(value).strip()

    return text.lower() if field == "email" else text


def column_value(field, text):
    """The Python value to write into a faculty column for a normalized text value."""
    if not text:
        return None

    if FACULTY_FIELDS[field]["type"] == DATE:
        return date.fromisoformat(text)

    return text


def field_label(field):
    meta = ALL_FIELDS.get(field)

    return meta["label"] if meta else field.replace("_", " ").capitalize()


def field_type(field):
    return ALL_FIELDS.get(field, {}).get("type", TEXT)


def is_office_field(field):
    return field in OFFICE_FIELDS
