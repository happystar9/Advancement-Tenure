from typing import Any

from pydantic import BaseModel

from app.errors import HttpError
from app.lib.js_values import to_iso_timestamp

PREPARE_STEPS = ("observations", "comprehensive")


class DossierReviewMark(BaseModel):
    facultyId: str
    name: Any = None
    role: str
    hasReviewedDossier: bool
    reviewedAt: Any = None
    hasPreparedComprehensive: bool
    comprehensivePreparedAt: Any = None


def parse_prepare_step(value):
    if value in PREPARE_STEPS:
        return value

    raise HttpError(400, "step must be observations or comprehensive")


def to_dossier_review_mark(row):
    reviewed_at = row.get("dossier_reviewed_at")
    prepared_at = row.get("comprehensive_prepared_at")

    return DossierReviewMark(
        facultyId=str(row.get("faculty_id")),
        name=row.get("name"),
        role="Lead" if row.get("role_name") == "fet_lead" else "Member",
        hasReviewedDossier=bool(reviewed_at),
        reviewedAt=to_iso_timestamp(reviewed_at),
        hasPreparedComprehensive=bool(prepared_at),
        comprehensivePreparedAt=to_iso_timestamp(prepared_at),
    ).model_dump()


def all_members_reviewed(marks):
    return len(marks) > 0 and all(row.get("hasReviewedDossier") for row in marks)


def to_dossier_review_payload(mark_rows):
    marks = [to_dossier_review_mark(row) for row in (mark_rows if mark_rows is not None else [])]

    return {
        "marks": marks,
        "allMembersReviewed": all_members_reviewed(marks),
    }
