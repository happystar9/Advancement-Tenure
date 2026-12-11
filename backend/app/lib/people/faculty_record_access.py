from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.request_ids import require_id
from app.lib.people.faculty_record import (
    built_fields,
    built_notes,
    record_values,
    tenure_base_year,
    year_labels,
)
from app.lib.people.record_fields import (
    MAX_REDUCTION,
    custom_banner_values,
    custom_record_keys,
    with_tenure_clock,
)
from app.lib.people.tenure_clock_preview import is_on_tenure_clock, review_terms
from app.repositories.people.faculty_record_repository import find_record_source


def require_record_admin(req):
    acting = acting_from_request(req)

    if acting["role_name"] != "admin":
        raise HttpError(403, "Only Academic Affairs can view the tenure record")

    return acting


def record_faculty_id(req):
    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    return faculty_id


def reduction_choices():
    return [
        {"value": "" if years == 0 else str(years), "label": "None" if years == 0 else f"{years} year{'' if years == 1 else 's'}"}
        for years in range(MAX_REDUCTION + 1)
    ]


async def load_record(faculty_id):
    source = await find_record_source(faculty_id)

    if source is None:
        raise HttpError(404, "Faculty not found")

    faculty = source["faculty"]
    years = year_labels(faculty.get("first_hire_date"))
    built = {
        **built_fields(faculty, source["reviews"]),
        **built_notes(faculty, source["reviews"], years),
    }

    base_year = tenure_base_year(faculty)
    values = with_tenure_clock(record_values(built, source["overrides"]), base_year)
    record = {
        "values": values,
        "reviewTerms": review_terms(values.get("hired"), values.get("track"), values.get("tenureReduction")),
        "customFields": custom_record_keys(source["custom_columns"]),
        "bannerValues": custom_banner_values(source["custom_columns"], source["banner_values"]),
        "choices": source["choices"],
        "tenureBaseYear": base_year,
        "reductionChoices": reduction_choices(),
        "isOnTenureClock": is_on_tenure_clock(faculty.get("tenure_status")),
    }

    return faculty, built, record


def saved_base_year(faculty, body):
    """Tenure base year using the start date and track being saved, so eligibility follows them."""
    fields = body.get("fields") if isinstance(body, dict) else None
    fields = fields if isinstance(fields, dict) else {}
    saved = dict(faculty)
    hired = fields.get("hired")
    track = fields.get("track")

    if isinstance(hired, str):
        saved["first_hire_date"] = hired.strip()

    if "track" in fields and (track is None or isinstance(track, str)):
        saved["tenure_status"] = (track or "").strip() or None

    return tenure_base_year(saved)
