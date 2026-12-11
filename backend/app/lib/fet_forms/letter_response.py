from datetime import timedelta
from typing import Any

from pydantic import BaseModel

from app.errors import HttpError
from app.lib.auth.acting import acting_from_request, require_staff_actor
from app.lib.auth.roles import FET_ROLES
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.review_form_access import require_actor, require_review
from app.lib.js_values import js_number, parse_js_date, to_iso_timestamp
from app.lib.fet_forms.packet_lock import raise_if_packet_closed
from app.repositories.fet_forms.review_packet_repository import find_packet_lock_reason
from app.repositories.fet_forms.review_form_repository import find_assignment_roles

async def require_letter_response_access(req, review_id):
    acting = acting_from_request(req)
    role_name = acting["role_name"]
    is_admin = role_name == "admin"

    if is_admin:
        return {
            "actor": {"id": None},
            "isAdmin": True,
            "review": await require_review(review_id),
            "kind": "admin",
            "canWrite": False,
        }

    if role_name == "atc":
        await require_staff_actor(req, "atc", "A&T staff access is required")
        return {"actor": {"id": None}, "isAdmin": False,
                "review": await require_review(review_id), "kind": "atc", "canWrite": False}

    access = await require_actor(req)
    actor = access["actor"]
    review = await require_review(review_id)
    kind = letter_response_kind(role_name, actor, review)
    roles = await find_assignment_roles(review_id, actor.get("id"))
    is_fet = has_fet_role([row.get("roleName") for row in roles])

    if not is_admin and not kind and not is_fet:
        raise HttpError(403, "You cannot view these responses")

    lock_reason = await find_packet_lock_reason(review_id)

    return {
        "actor": actor,
        "isAdmin": is_admin,
        "review": review,
        "kind": "admin" if is_admin else (kind or ("fet" if is_fet else None)),
        "packetLockReason": lock_reason,
        "canWrite": can_write_letter_response("admin" if is_admin else kind, review, lock_reason is not None),
    }


async def require_letter_response_writer(req, review_id):
    access = await require_letter_response_access(req, review_id)

    raise_if_packet_closed(access.get("packetLockReason"), "write a response")

    if not access["canWrite"]:
        raise HttpError(403, "You cannot write a response until the letter is shared with you")

    return access


RESPONSE_CATEGORY = "Response letters"
MAX_RESPONSE_LENGTH = 20000


class AttachmentDto(BaseModel):
    docId: Any = None
    name: Any = None
    uploadedAt: Any = None


class ResponseDto(BaseModel):
    id: Any = None
    authorRole: Any = None
    authorRoleLabel: str = ""
    authorName: str = ""
    authorId: str = ""
    content: str = ""
    isSubmitted: bool = False
    createdAt: Any = None
    updatedAt: Any = None
    supersededAt: Any = None
    attachments: list[AttachmentDto]


class LetterResponsesPayload(BaseModel):
    reviewId: Any = None
    facultyName: Any = None
    department: Any = None
    reviewType: Any = None
    targetRank: Any = None
    sentAt: Any = None
    revisedAt: Any = None
    dueAt: Any = None
    isDueOverdue: bool = False
    # The response due date has passed (from the next day, school time), so the packet can go without every response.
    isDuePassed: bool = False
    viewerKind: Any = None
    canWrite: Any = None
    # "packet" once the FET packet is submitted, "ended" once the review is ended early, otherwise None.
    packetLockReason: Any = None
    # The viewer has a submitted response on record, even while a newer draft of it is open.
    hasSubmitted: bool = False
    responses: Any = None
    mine: Any = None
    previous: Any = None
    people: Any = None


def parse_response_content(value):
    content = str(value if value is not None else "")

    if len(content) > MAX_RESPONSE_LENGTH:
        raise HttpError(400, "Response is too long")

    return content


def read_response_upload(file):
    return read_form_upload(file, allowed=None)


def to_attachment_dto(row):
    return AttachmentDto(
        docId=row.get("doc_id"),
        name=row.get("doc_name"),
        uploadedAt=to_iso_timestamp(row.get("updated_at")),
    ).model_dump()


def to_response_dto(row, review):
    author_role = author_role_for_faculty(row.get("created_by_faculty_id"), review)

    return ResponseDto(
        id=row.get("id"),
        authorRole=author_role,
        authorRoleLabel=author_role_label(author_role),
        authorName=row.get("author_name") or "",
        authorId=str(row.get("created_by_faculty_id")),
        content=row.get("content") or "",
        isSubmitted=bool(row.get("is_submitted")),
        createdAt=to_iso_timestamp(row.get("created_at")),
        updatedAt=to_iso_timestamp(row.get("updated_at")),
        supersededAt=to_iso_timestamp(row.get("superseded_at")),
        attachments=[
            AttachmentDto(**to_attachment_dto(item))
            for item in (row.get("attachments") if row.get("attachments") is not None else [])
        ],
    ).model_dump()


def _name_or_none(value):
    name = str(value or "").strip()

    return name or None


def _review_people(review):
    return {
        "candidate": _name_or_none(review.get("candidateName")),
        "chair": _name_or_none(review.get("chairName")),
        "dean": _name_or_none(review.get("deanName")),
    }


def to_letter_responses_payload(
    *, review, viewer_kind, can_write, responses, mine, due_at=None, previous=None, packet_lock_reason=None,
    is_due_overdue=False, is_due_passed=False, has_submitted=False,
):
    return LetterResponsesPayload(
        reviewId=review.get("id"),
        facultyName=review.get("candidateName"),
        department=review.get("candidateDepartment"),
        reviewType=review.get("reviewType"),
        targetRank=review.get("targetRank"),
        sentAt=to_iso_timestamp(review.get("lorSentAt")),
        revisedAt=to_iso_timestamp(review.get("lorRevisedAt")),
        dueAt=due_at if due_at is not None else response_due_at(review.get("lorSentAt")),
        isDueOverdue=bool(is_due_overdue),
        isDuePassed=bool(is_due_passed),
        viewerKind=viewer_kind,
        canWrite=can_write,
        packetLockReason=packet_lock_reason,
        hasSubmitted=bool(has_submitted),
        responses=responses,
        mine=mine,
        previous=previous or [],
        people=_review_people(review),
    ).model_dump()


RESPONSE_DUE_DAYS = 14


def add_utc_days(value, days):
    parsed = parse_js_date(value)

    if parsed is None:
        return None

    return to_iso_timestamp(parsed + timedelta(days=days))


def response_due_at(sent_at):
    if not sent_at:
        return None

    return add_utc_days(sent_at, RESPONSE_DUE_DAYS)


def letter_response_kind(role_name, actor, review):
    if role_name == "admin":
        return "admin"

    if not actor or not review:
        return None

    actor_id = js_number(actor.get("id"))
    candidate_id = js_number(review.get("candidateId"))

    if role_name == "faculty_member" and actor_id == candidate_id:
        return "candidate"

    if role_name == "department_chair" and actor.get("department") == review.get("candidateDepartment"):
        return "chair"

    if role_name == "division_dean" and actor.get("division") == review.get("candidateDivision"):
        return "dean"

    return None


def has_fet_role(role_names):
    return any(name in FET_ROLES for name in (role_names or []))


def can_write_letter_response(kind, review, is_packet_closed=False):
    if is_packet_closed:
        return False

    if kind == "admin":
        return True

    if kind == "candidate":
        return bool(review and review.get("lorSentCandidate"))

    if kind == "chair":
        return bool(review and review.get("lorSentChair"))

    if kind == "dean":
        return bool(review and review.get("lorSentDean"))

    return False


def author_role_for_faculty(faculty_id, review):
    person_id = js_number(faculty_id)
    review = review or {}

    if person_id == js_number(review.get("candidateId")):
        return "candidate"

    if person_id == js_number(review.get("chairId")):
        return "chair"

    if person_id == js_number(review.get("deanId")):
        return "dean"

    return "other"


def author_role_label(role):
    if role == "candidate":
        return "Candidate"

    if role == "chair":
        return "Department Chair"

    if role == "dean":
        return "Division Dean"

    return "Response"


def can_view_response(viewer_kind, author_role, is_own, is_submitted):
    if is_own or viewer_kind == "admin":
        return True

    if not is_submitted:
        return False

    if viewer_kind in ("fet", "atc"):
        return True

    if viewer_kind == "chair":
        return author_role in ("candidate", "dean")

    if viewer_kind == "dean":
        return author_role in ("candidate", "chair")

    if viewer_kind == "candidate":
        return author_role in ("chair", "dean")

    return False
