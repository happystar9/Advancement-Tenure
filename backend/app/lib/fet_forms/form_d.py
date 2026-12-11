from typing import Any

from pydantic import BaseModel

from app.errors import HttpError, ValidationError
from app.lib.fet_forms.ended_access import members_pending_message
from app.lib.fet_forms.form_criteria import as_string, parse_rated_criterion
from app.lib.fet_forms.form_work_product import to_work_product_dto
from app.lib.fet_forms.member_role_label import member_role_label
from app.lib.js_values import to_iso_timestamp


def parse_criterion(value):
    return parse_rated_criterion(value, FormDCriterion, "impression", ("evidence", "comments"), FORM_D_IMPRESSIONS)


def parse_criteria_section(listing, count):
    if not isinstance(listing, list) or len(listing) != count:
        raise ValidationError("Criteria sections must match Form D")

    return [parse_criterion(item) for item in listing]


def parse_form_d_payload(body) -> dict[str, Any]:
    payload = None

    if isinstance(body, dict):
        payload = body.get("payload")
        if payload is None:
            payload = body

    if not isinstance(payload, dict):
        raise ValidationError("Payload is required")

    header_in = payload.get("header")

    if not isinstance(header_in, dict):
        raise ValidationError("Header is required")

    criteria = {}

    for section in FORM_D_SECTIONS:
        criteria_obj = payload.get("criteria")
        section_source = criteria_obj.get(section["id"]) if isinstance(criteria_obj, dict) else None
        criteria[section["id"]] = parse_criteria_section(section_source, section["count"])

    action_plan = None if payload.get("actionPlan") is None else as_string(payload.get("actionPlan"))

    return FormDPayload(
        header=FormDHeader(
            facultyName=as_string(header_in.get("facultyName")),
            date=as_string(header_in.get("date")),
            undergoing=as_string(header_in.get("undergoing")),
            reviewerName=as_string(header_in.get("reviewerName")),
        ),
        criteria={
            key: [FormDCriterion(**item) for item in items]
            for key, items in criteria.items()
        },
        actionPlan=action_plan or None,
    ).model_dump()


def form_d_submit_error(payload):
    errors = []
    has_missing_ratings = False
    has_missing_evidence = False

    for section in FORM_D_SECTIONS:
        for item in (payload.get("criteria") or {}).get(section["id"]) or []:
            if item.get("impression") == "":
                has_missing_ratings = True

            if not as_string(item.get("evidence")).strip():
                has_missing_evidence = True

    if has_missing_ratings:
        errors.append(
            "All ratings (Exceeds Expectations, Meets Expectations, Does Not Meet Expectations) are required to submit"
        )

    if has_missing_evidence:
        errors.append("Evidence is required for every criterion to submit")

    return "\n".join(errors) if errors else None


FORM_D_SECTIONS = [
    {"id": "teaching", "count": 5},
    {"id": "professional-development", "count": 3},
    {"id": "service", "count": 4},
]

FORM_D_IMPRESSIONS = {
    "",
    "Exceeds Expectations",
    "Meets Expectations",
    "Does Not Meet Expectations",
}


class FormDCriterion(BaseModel):
    evidence: str = ""
    comments: str = ""
    impression: str = ""


class FormDHeader(BaseModel):
    facultyName: str = ""
    date: str = ""
    undergoing: str = ""
    reviewerName: str = ""


class FormDPayload(BaseModel):
    header: FormDHeader
    criteria: dict[str, list[FormDCriterion]]
    actionPlan: str | None = None


def empty_criteria():
    return {
        "teaching": [FormDCriterion() for _ in range(5)],
        "professional-development": [FormDCriterion() for _ in range(3)],
        "service": [FormDCriterion() for _ in range(4)],
    }


def empty_form_d_payload(options=None):
    options = options if isinstance(options, dict) else {}

    return FormDPayload(
        header=FormDHeader(
            facultyName=as_string(options.get("facultyName")),
            date="",
            undergoing=as_string(options.get("undergoing")),
            reviewerName=as_string(options.get("reviewerName")),
        ),
        criteria=empty_criteria(),
        actionPlan=None,
    ).model_dump()


# Import after the models and helpers: form_d_parse imports them from this module.


STATUS_ALIASES = {"acknowledged": "agreed"}
ACK_STATUSES = {"pending", "agreed", "disagreed"}
DECIDED_STATUSES = {"agreed", "disagreed"}

FORM_D_ALL_ACKED_SQL = """
  EXISTS (
    SELECT 1
    FROM fac_review agreed_fr
    JOIN role agreed_role ON agreed_role.id = agreed_fr.role_id
    WHERE agreed_fr.review_id = rv.id
      AND agreed_role.name IN ('fet_lead', 'fet_member')
      AND agreed_fr.removed_at IS NULL
  )
  AND NOT EXISTS (
    SELECT 1
    FROM fac_review open_fr
    JOIN role open_role ON open_role.id = open_fr.role_id
    WHERE open_fr.review_id = rv.id
      AND open_role.name IN ('fet_lead', 'fet_member')
      AND open_fr.removed_at IS NULL
      AND open_fr.form_d_ack_status IS NULL
  )
"""


class AcknowledgmentDto(BaseModel):
    facultyId: str
    name: Any = None
    role: str
    status: str
    decidedAt: Any = None
    # The member's access window has ended, so they cannot mark until an admin extends it.
    isAccessEnded: bool = False


def parse_ack_status(value):
    status = STATUS_ALIASES.get(str(value or "").strip().lower(), str(value or "").strip().lower())

    if status not in ACK_STATUSES:
        raise HttpError(400, "Invalid acknowledgment status")

    return status


def stored_ack_status(status):
    if status in {"agreed", "acknowledged"}:
        return True

    if status == "disagreed":
        return False

    return None


def ack_status_label(value):
    if value is True:
        return "agreed"

    if value is False:
        return "disagreed"

    return "pending"


def to_acknowledgment_dto(row):
    return AcknowledgmentDto(
        facultyId=str(row.get("faculty_id")),
        name=row.get("name"),
        role="Lead" if row.get("role_name") == "fet_lead" else "Member",
        status=ack_status_label(row.get("form_d_ack_status")),
        decidedAt=to_iso_timestamp(row.get("form_d_ack_at")),
        isAccessEnded=bool(row.get("is_access_ended")),
    ).model_dump()


def all_members_acknowledged(acknowledgments):
    return (
        len(acknowledgments) > 0
        and all(row.get("status") in DECIDED_STATUSES for row in acknowledgments)
    )


def comprehensive_share_error(status, acknowledgment_rows):
    if status != "submitted":
        return "Submit the comprehensive review before the letter can be sent"

    acknowledgments = [to_acknowledgment_dto(row) for row in acknowledgment_rows or []]

    if not all_members_acknowledged(acknowledgments):
        return members_pending_message(
            "All FET members must agree or disagree with the comprehensive review "
            "before the letter can be sent",
            acknowledgments,
        )

    return None


def to_additional_review_dto(row):
    product = to_work_product_dto(
        row, {"submittedAt": to_iso_timestamp(row.get("submitted_at"))} if row else None,
    )

    if product is None:
        return None

    role_name = row.get("role_name")

    return {
        **product,
        "kind": "additional",
        "ownerFacultyId": str(row.get("owner_faculty_id") or ""),
        "ownerName": row.get("owner_name"),
        "ownerRole": member_role_label(role_name, row.get("is_owner_removed")),
        "isOwnerRemoved": bool(row.get("is_owner_removed")),
    }


def to_comprehensive_payload(row, acknowledgment_rows, additional_rows=None):
    acknowledgments = [
        to_acknowledgment_dto(item)
        for item in (acknowledgment_rows if acknowledgment_rows is not None else [])
    ]
    product = to_work_product_dto(
        row, {"submittedAt": to_iso_timestamp(row.get("submitted_at"))} if row else None,
    )
    all_acked = all_members_acknowledged(acknowledgments)
    record = None

    if product is not None:
        record = {
            **product,
            "acknowledgments": acknowledgments,
            "allMembersAcknowledged": all_acked,
        }

    additional_reviews = [
        item
        for item in (
            to_additional_review_dto(entry) for entry in (additional_rows or [])
        )
        if item
    ]

    return {
        "record": record,
        "acknowledgments": acknowledgments,
        "allMembersAcknowledged": all_acked,
        "additionalReviews": additional_reviews,
    }
