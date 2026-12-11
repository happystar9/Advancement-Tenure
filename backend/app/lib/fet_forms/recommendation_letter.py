from typing import Any

from pydantic import BaseModel

from app.errors import HttpError
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.member_role_label import member_role_label
from app.lib.js_values import to_iso_timestamp

LETTER_CATEGORY = "FET recommendation letter"

LETTER_EXISTS_SQL = """
  EXISTS (
    SELECT 1
    FROM doc_review dr
    JOIN doc letter_doc ON letter_doc.id = dr.doc_id
    JOIN dossier_category letter_cat ON letter_cat.id = letter_doc.category_id
    WHERE dr.review_id = rv.id
      AND letter_cat.label = 'FET recommendation letter'
  )
"""

LETTER_AUTHOR_SQL = """
  (
    SELECT TRIM(author.first_name || ' ' || author.last_name)
    FROM doc_review dr
    JOIN doc letter_doc ON letter_doc.id = dr.doc_id
    JOIN dossier_category letter_cat ON letter_cat.id = letter_doc.category_id
    JOIN faculty author ON author.id = letter_doc.updated_by_faculty_id
    WHERE dr.review_id = rv.id
      AND letter_cat.label = 'FET recommendation letter'
    ORDER BY letter_doc.updated_at DESC, letter_doc.id DESC
    LIMIT 1
  )
"""


class RecommendationLetterDto(BaseModel):
    id: Any = None
    reviewId: Any = None
    docId: Any = None
    name: Any = None
    uploadedAt: Any = None
    uploadedBy: str = ""


def read_pdf_upload(file):
    return read_form_upload(file, allowed={"pdf"}, type_error="Only PDF files are allowed")


def to_recommendation_letter_dto(row):
    if row is None:
        return None

    return RecommendationLetterDto(
        id=row.get("id"),
        reviewId=row.get("review_id"),
        docId=row.get("doc_id"),
        name=row.get("doc_name"),
        uploadedAt=to_iso_timestamp(row.get("updated_at")),
        uploadedBy=row.get("uploaded_by") or "",
    ).model_dump()


STATUS_ALIASES = {"acknowledged": "agreed"}
ACK_STATUSES = {"agreed", "disagreed"}
DECIDED_STATUSES = {"agreed", "disagreed"}

LETTER_ALL_AGREED_SQL = """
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
      AND open_fr.lor_approval_status IS NULL
  )
"""


class AgreementDto(BaseModel):
    facultyId: str
    name: Any = None
    role: str
    status: str
    decidedAt: Any = None
    # The member's access window has ended, so they cannot mark until an admin extends it.
    isAccessEnded: bool = False


def parse_agreement_status(value):
    status = STATUS_ALIASES.get(str(value or "").strip().lower(), str(value or "").strip().lower())

    if status not in ACK_STATUSES:
        raise HttpError(400, "Invalid acknowledgment status")

    return status


def stored_approval_status(status):
    if status in {"agreed", "acknowledged"}:
        return True

    if status == "disagreed":
        return False

    return None


def approval_status_label(value):
    if value is True:
        return "agreed"

    if value is False:
        return "disagreed"

    return "pending"


def to_agreement_dto(row):
    return AgreementDto(
        facultyId=str(row.get("faculty_id")),
        name=row.get("name"),
        role="Lead" if row.get("role_name") == "fet_lead" else "Member",
        status=approval_status_label(row.get("lor_approval_status")),
        decidedAt=to_iso_timestamp(row.get("lor_approval_decided_at")),
        isAccessEnded=bool(row.get("is_access_ended")),
    ).model_dump()


def all_members_agreed(agreements):
    return len(agreements) > 0 and all(row.get("status") in DECIDED_STATUSES for row in agreements)


def empty_letter_shell():
    return {
        "id": None,
        "reviewId": None,
        "docId": None,
        "name": None,
        "uploadedAt": None,
        "uploadedBy": "",
    }


def to_letter_payload(
    letter_row,
    agreement_rows,
    dissent_rows=None,
    is_packet_submitted=False,
    is_packet_closed=False,
    all_feedback_received=False,
):
    letter = to_recommendation_letter_dto(letter_row) or empty_letter_shell()
    agreements = [
        to_agreement_dto(row)
        for row in (agreement_rows if agreement_rows is not None else [])
    ]
    dissent_letters = [
        to_dissent_letter_dto(row)
        for row in (dissent_rows if dissent_rows is not None else [])
    ]

    return {
        **letter,
        "agreements": agreements,
        "allMembersAcknowledged": all_members_agreed(agreements),
        "dissentLetters": dissent_letters,
        "isPacketSubmitted": bool(is_packet_submitted),
        # Closed also covers a review ended early, so the pages hide edits the handlers would refuse.
        "isPacketClosed": bool(is_packet_closed or is_packet_submitted),
        "allFeedbackReceived": bool(all_feedback_received),
    }


DISSENT_CATEGORY = "FET letter of dissent"


class DissentLetterDto(BaseModel):
    facultyId: str
    name: Any = None
    role: str
    isRemoved: bool = False
    docId: Any = None
    uploadedAt: Any = None


def to_dissent_letter_dto(row):
    role_name = row.get("role_name")

    return DissentLetterDto(
        facultyId=str(row.get("faculty_id")),
        name=row.get("name"),
        role=member_role_label(role_name, row.get("is_removed")),
        isRemoved=bool(row.get("is_removed")),
        docId=row.get("doc_id"),
        uploadedAt=to_iso_timestamp(row.get("updated_at")),
    ).model_dump()


SHARE_RECIPIENTS = [
    {"id": "candidate", "label": "Candidate"},
    {"id": "department_chair", "label": "Department Chair"},
    {"id": "dean", "label": "Dean"},
]

SHARE_RECIPIENT_IDS = {row["id"] for row in SHARE_RECIPIENTS}
ALL_SHARE_RECIPIENTS = [row["id"] for row in SHARE_RECIPIENTS]

LETTER_SENT_SQL = "rv.lor_sent_at IS NOT NULL"


class ShareDto(BaseModel):
    sentAt: Any = None
    revisedAt: Any = None
    sentTo: list[str]


def parse_share_recipients(value):
    selected = []

    for item in value if isinstance(value, list) else []:
        recipient_id = str(item or "").strip()

        if recipient_id not in SHARE_RECIPIENT_IDS or recipient_id in selected:
            continue

        selected.append(recipient_id)

    if len(selected) == 0:
        raise HttpError(400, "Select at least one recipient")

    return selected


def to_share_dto(row):
    if row is None:
        return ShareDto(sentAt=None, sentTo=[]).model_dump()

    sent_to = []

    if row.get("lor_sent_candidate"):
        sent_to.append("candidate")

    if row.get("lor_sent_chair"):
        sent_to.append("department_chair")

    if row.get("lor_sent_dean"):
        sent_to.append("dean")

    return ShareDto(
        sentAt=to_iso_timestamp(row.get("lor_sent_at")),
        revisedAt=to_iso_timestamp(row.get("lor_revised_at")),
        sentTo=sent_to,
    ).model_dump()


def with_share(payload, share_row):
    if payload is None:
        return None

    share = to_share_dto(share_row)

    return {
        **payload,
        "sentAt": share["sentAt"],
        "revisedAt": share["revisedAt"],
        "sentTo": share["sentTo"],
    }


def recipient_flags(recipients):
    return {
        "candidate": "candidate" in recipients,
        "chair": "department_chair" in recipients,
        "dean": "dean" in recipients,
    }


def all_recipient_flags():
    return recipient_flags(ALL_SHARE_RECIPIENTS)
