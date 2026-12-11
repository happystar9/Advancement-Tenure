import re
from typing import Any

from pydantic import BaseModel

from app.errors import HttpError, ValidationError
from app.lib.fet_forms.form_criteria import as_string, parse_rated_criterion


def parse_criterion(value):
    return parse_rated_criterion(value, FormCCriterion, "rating", ("moments", "comments"), FORM_C_RATINGS)


def parse_form_c_payload(body) -> dict[str, Any]:
    payload = None

    if isinstance(body, dict):
        payload = body.get("payload")
        if payload is None:
            payload = body

    if not isinstance(payload, dict):
        raise ValidationError("Payload is required")

    form_type = parse_form_type(payload.get("formType"))

    if form_type is None:
        raise ValidationError("Form type is not valid")

    criteria_in = payload.get("criteria")
    expected = FORM_C_CRITERIA_COUNT[form_type]

    if not isinstance(criteria_in, list) or len(criteria_in) != expected:
        raise ValidationError("Criteria count does not match the form type")

    criteria = [parse_criterion(item) for item in criteria_in]

    return FormCPayload(
        formType=form_type,
        facultyName=as_string(payload.get("facultyName")),
        courseObserved=as_string(payload.get("courseObserved")),
        date=as_string(payload.get("date")),
        numberOfStudents=as_string(payload.get("numberOfStudents")),
        dayTimeRoom=as_string(payload.get("dayTimeRoom")),
        criteria=[FormCCriterion(**item) for item in criteria],
        strengths=as_string(payload.get("strengths")),
        questions=as_string(payload.get("questions")),
        suggestions=as_string(payload.get("suggestions")),
        additionalComments=as_string(payload.get("additionalComments")),
    ).model_dump()


def form_c_submit_error(payload):
    errors = []
    form_type = parse_form_type(payload.get("formType")) or FORM_C_DEFAULT_TYPE
    criteria = payload.get("criteria") or []

    if not as_string(payload.get("courseObserved")).strip():
        errors.append("Course observed is required to submit")

    if not ISO_DATE.fullmatch(payload.get("date") or ""):
        errors.append("Observation date is required to submit")

    if any(item.get("rating") == "" for item in criteria):
        errors.append("All ratings are required to submit")

    if any(not as_string(item.get("moments")).strip() for item in criteria):
        errors.append("Evidence is required for every criterion to submit")

    if any(not as_string(payload.get(key)).strip() for key in FORM_C_REQUIRED_PROMPTS[form_type]):
        errors.append("Strengths, questions, and suggestions are required to submit")

    return "\n".join(errors) if errors else None


def observation_list_fields(payload):
    if payload is None:
        return {"courseObserved": None, "observedOn": None}

    date = as_string(payload.get("date"))

    return {
        "courseObserved": as_string(payload.get("courseObserved"))[:64] or None,
        "observedOn": date if ISO_DATE.fullmatch(date) else None,
    }


FORM_C_TYPES = ("c1", "c2", "c3")
FORM_C_DEFAULT_TYPE = "c1"
FORM_C_CRITERIA_COUNT = {
    "c1": 4,
    "c2": 8,
    "c3": 5,
}
FORM_C_REQUIRED_PROMPTS = {
    "c1": ("strengths", "questions", "suggestions"),
    "c2": (),
    "c3": ("strengths", "questions", "suggestions"),
}

FORM_C_RATINGS = {
    "",
    "Exceeds Expectations",
    "Meets Expectations",
    "Does Not Meet Expectations",
}

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class FormCCriterion(BaseModel):
    moments: str = ""
    comments: str = ""
    rating: str = ""


class FormCPayload(BaseModel):
    formType: str = FORM_C_DEFAULT_TYPE
    facultyName: str = ""
    courseObserved: str = ""
    date: str = ""
    numberOfStudents: str = ""
    dayTimeRoom: str = ""
    criteria: list[FormCCriterion]
    strengths: str = ""
    questions: str = ""
    suggestions: str = ""
    additionalComments: str = ""


def parse_form_type(value, default=FORM_C_DEFAULT_TYPE):
    raw = as_string(value).strip().lower()

    if not raw:
        return default

    if raw not in FORM_C_TYPES:
        return None

    return raw


def parse_required_form_type(value):
    raw = as_string(value).strip().lower()

    if raw not in FORM_C_TYPES:
        return None

    return raw


def empty_form_c_payload(options=None):
    options = options if isinstance(options, dict) else {}
    form_type = parse_form_type(options.get("formType")) or FORM_C_DEFAULT_TYPE
    count = FORM_C_CRITERIA_COUNT[form_type]

    return FormCPayload(
        formType=form_type,
        facultyName=as_string(options.get("facultyName")),
        courseObserved="",
        date="",
        numberOfStudents="",
        dayTimeRoom="",
        criteria=[FormCCriterion() for _ in range(count)],
        strengths="",
        questions="",
        suggestions="",
        additionalComments="",
    ).model_dump()


# Import after the models and helpers: form_c_parse imports them from this module.


EVIDENCE_CATEGORY = "Course observations from fellow faculty"


def parse_criterion_index(value, form_type):
    count = FORM_C_CRITERIA_COUNT.get(form_type or FORM_C_DEFAULT_TYPE, 0)
    text = str(value if value is not None else "").strip()

    if not text.isdigit() or int(text) >= count:
        raise HttpError(400, "Choose a criterion for this evidence")

    return int(text)


def assert_can_attach_evidence(observation):
    if observation.get("status") == "submitted":
        raise HttpError(409, "Already submitted")

    if observation.get("source") != "form":
        raise HttpError(409, "Evidence can only be added to an online observation")
