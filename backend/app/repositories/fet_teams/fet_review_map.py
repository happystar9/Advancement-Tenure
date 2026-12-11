from typing import Any, List

from pydantic import BaseModel, Field

from app.lib.dossiers.dossier_finished import is_review_open
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.fet_forms.step_due_extensions import step_due_extensions
from app.lib.fet_teams.admin_progress import admin_progress_steps
from app.lib.js_values import to_iso_date, to_iso_timestamp
from app.lib.people.id_photo import id_photo_url
from app.lib.people.review_type_label import format_review_type, resolved_target_rank
from app.lib.review_types import goes_to_board
from app.lib.table.overdue import deadline_overdue, finished_deadlines, is_overdue, is_row_settled
from app.lib.table.table_format import format_label, person_name
from app.repositories.dossiers.dossier_contents import dossier_percent
from app.repositories.row_values import number_or_0


class RosterMember(BaseModel):
    id: Any
    name: Any
    department: Any
    division: Any
    tenureStatus: Any
    rank: Any
    role: Any
    hasReviewedDossier: bool
    dossierReviewedAt: Any = None
    hasPreparedComprehensive: bool
    comprehensivePreparedAt: Any = None


class FetTeam(BaseModel):
    deadlines: dict = Field(default_factory=dict)
    dueExtensions: dict = Field(default_factory=dict)
    id: Any
    reviewId: Any
    facultyId: Any
    faculty: Any
    photoUrl: Any = None
    department: Any
    division: Any
    reviewFor: Any
    reviewType: Any
    reviewTypeLabel: Any
    targetRank: Any
    lead: Any
    members: List[Any]
    roster: List[Any]
    due: Any
    dateStarted: Any
    createdAt: Any
    updatedAt: Any
    currentStep: Any
    observationsDone: Any
    chair: Any
    hasLetter: bool
    letterAuthor: Any
    hasMemberAgreement: bool
    hasLetterSent: bool
    letterSentAt: Any
    hasResponse: bool
    isFinalSubmitted: bool
    isFetForward: bool
    fetForwardChangedAt: Any
    hasAtRecommendation: bool = False
    isAtRecommended: bool = False
    isAtForward: bool = False
    isProvostForward: bool = False
    hasProvostDecision: bool = False
    isPresApprove: bool = False
    hasPresidentDecision: bool = False
    goesToBoard: bool = False
    isBotApprove: bool = False
    hasBoardDecision: bool = False
    isAaCleared: bool = True
    aaStatus: Any = None
    dossierPercent: int = 0
    isDossierDueExtended: bool = False
    endedEarlyAt: Any = None
    endedEarlyReason: Any = None
    isOpen: bool = True
    isSettled: bool = False
    deadlineOverdue: dict = Field(default_factory=dict)
    isDueOverdue: bool = False
    adminSteps: List[Any] = Field(default_factory=list)


def to_roster_member(row):
    reviewed_at = row.get("dossier_reviewed_at")
    prepared_at = row.get("comprehensive_prepared_at")

    return RosterMember(
        id=str(row["id"]),
        name=person_name(row["first_name"], row["last_name"]),
        department=row["department"],
        division=row["division"],
        tenureStatus=row["tenure_status"],
        rank=row["rank"],
        role="Lead" if row["role_name"] == "fet_lead" else "Member",
        hasReviewedDossier=bool(reviewed_at),
        dossierReviewedAt=to_iso_timestamp(reviewed_at),
        hasPreparedComprehensive=bool(prepared_at),
        comprehensivePreparedAt=to_iso_timestamp(prepared_at),
    ).model_dump()


def fet_current_step(observation_count):
    count = number_or_0(observation_count)

    if count > 0:
        return f"Observations · {count}"

    return "Not started"


def to_fet_team(review, roster, semesters=()):
    team = _to_fet_team(review, roster, semesters)

    return {**team, "adminSteps": admin_progress_steps(team)}


def _team_overdue(review, deadlines, semesters):
    """Overdue flags for the team's deadlines and its packet due date, by the shared overdue rule."""
    is_settled = is_row_settled(review, semesters)
    is_fet_forward = bool(review.get("fet_forward"))
    finished = finished_deadlines(
        is_dossier_in=review.get("aa_status") in ("pending", "approved"),
        is_letter_sent=bool(review.get("has_letter_sent")),
        is_fet_forward=is_fet_forward,
    )

    return {
        "isSettled": is_settled,
        "deadlineOverdue": deadline_overdue(deadlines, finished, is_settled),
        "isDueOverdue": is_overdue(review.get("date_due"), is_settled or is_fet_forward),
    }


def _to_fet_team(review, roster, semesters=()):
    lead = next((member for member in roster if member["role"] == "Lead"), None)
    members = [
        member["name"]
        for member in roster
        if member.get("role") != "Lead" and member.get("name")
    ]
    review_type = review["review_type"]
    target_rank = resolved_target_rank(
        review_type,
        review.get("target_rank"),
        review.get("rank"),
    )

    deadlines = review_deadlines(review, semesters)

    return FetTeam(
        deadlines=deadlines,
        dueExtensions=step_due_extensions(review),
        id=str(review["id"]),
        reviewId=review["id"],
        facultyId=str(review["faculty_id"]),
        faculty=person_name(review["first_name"], review["last_name"]),
        photoUrl=id_photo_url(review.get("badger_id")),
        department=review["department"],
        division=review["division"],
        reviewFor=format_label(review_type) if review_type else review_type,
        reviewType=review_type,
        reviewTypeLabel=format_review_type(review_type, target_rank),
        targetRank=target_rank,
        lead=lead["name"] if lead is not None else "—",
        members=members,
        roster=roster,
        due=to_iso_date(review["date_due"]),
        dateStarted=to_iso_date(review["date_started"]),
        createdAt=to_iso_timestamp(review["created_at"]),
        updatedAt=to_iso_timestamp(review["updated_at"]),
        currentStep=fet_current_step(review["observation_count"]),
        observationsDone=number_or_0(review["observation_count"]),
        chair=review["chair_name"] or "—",
        hasLetter=bool(review["has_letter"]),
        letterAuthor=review["letter_author"] or "",
        hasMemberAgreement=bool(review["has_all_agreed"]),
        hasLetterSent=bool(review["has_letter_sent"]),
        letterSentAt=to_iso_timestamp(review["lor_sent_at"]),
        hasResponse=bool(review["has_response"]),
        isFinalSubmitted=bool(review["at_forward"]),
        isFetForward=bool(review["fet_forward"]),
        fetForwardChangedAt=to_iso_timestamp(review["fet_forward_changed_at"]),
        hasAtRecommendation=review.get("at_recommend") is not None and bool(review.get("at_forward")),
        isAtRecommended=bool(review.get("at_recommend")),
        isAtForward=bool(review.get("at_forward")),
        isProvostForward=bool(review.get("provost_forward")),
        hasProvostDecision=bool(review.get("provost_changed_at")),
        isPresApprove=bool(review.get("pres_approve")),
        hasPresidentDecision=bool(review.get("pres_changed_at")),
        goesToBoard=goes_to_board(review_type),
        isBotApprove=bool(review.get("bot_approve")),
        hasBoardDecision=bool(review.get("bot_approve")) or bool(review.get("bot_changed_at")),
        isAaCleared=bool(review.get("is_aa_cleared", True)),
        aaStatus=review.get("aa_status"),
        dossierPercent=dossier_percent(review.get("filled_dossier_labels")),
        isDossierDueExtended=bool(review.get("due_extended_to")),
        endedEarlyAt=to_iso_timestamp(review.get("ended_early_at")),
        endedEarlyReason=review.get("ended_early_reason"),
        isOpen=is_review_open(review, semesters),
        **_team_overdue(review, deadlines, semesters),
    ).model_dump()
