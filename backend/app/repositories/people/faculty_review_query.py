from typing import Any, Optional

from pydantic import BaseModel

from app.lib.people.id_photo import id_photo_url
from app.repositories.people.faculty_sql import FACULTY_SQL as FACULTY_SQL


class LatestReview(BaseModel):
    id: Any
    type: Any
    dateStarted: Any
    dateDue: Any
    isPresApprove: Any
    isProvostForward: Any
    isBotApprove: Any
    isAtForward: Any
    isFetForward: Any = None
    endedEarlyAt: Any = None
    atChangedAt: Any = None
    provostChangedAt: Any = None
    presChangedAt: Any = None
    botChangedAt: Any = None
    fetLeadName: Any
    fetTeamNames: Any
    targetRank: Any = None


class Faculty(BaseModel):
    id: Any
    firstName: Any
    lastName: Any
    email: Any
    department: Any
    division: Any
    tenureStatus: Any
    employeeClass: Any = None
    rank: Any
    roleName: Any
    officeName: Any = None
    deanName: Any
    chairName: Any
    latestReview: Optional[LatestReview]
    employmentStart: Any = None
    rankStartedOn: Any = None
    hasTerminalDegree: Any = False
    wantsAdvancement: Any = None
    advancementPreferenceChangedAt: Any = None
    hasInterimReview: Any = False
    tenureReduction: Any = None
    badgerId: Any = None
    photoUrl: Any = None
    mouFiles: Any = None
    leftOn: Any = None


def to_latest_review(row):
    if not row.get("review_id"):
        return None

    return LatestReview(
        id=row["review_id"],
        type=row["review_type"],
        dateStarted=row["date_started"],
        dateDue=row["date_due"],
        isPresApprove=row["pres_approve"],
        isProvostForward=row["provost_forward"],
        isBotApprove=row["bot_approve"],
        isAtForward=row["at_forward"],
        isFetForward=row.get("fet_forward"),
        endedEarlyAt=row.get("ended_early_at"),
        atChangedAt=row.get("at_changed_at"),
        provostChangedAt=row.get("provost_changed_at"),
        presChangedAt=row.get("pres_changed_at"),
        botChangedAt=row.get("bot_changed_at"),
        fetLeadName=row["fet_lead_name"],
        fetTeamNames=row["fet_team_names"],
        targetRank=row.get("target_rank"),
    )


def to_faculty(row):
    return Faculty(
        id=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        email=row["email"],
        department=row["department"],
        division=row["division"],
        tenureStatus=row["tenure_status"],
        employeeClass=row.get("employee_class"),
        rank=row["rank"],
        roleName=row["role_name"],
        officeName=row.get("office_name"),
        deanName=row["dean_name"],
        chairName=row["chair_name"],
        latestReview=to_latest_review(row),
        employmentStart=row.get("first_hire_date"),
        rankStartedOn=row.get("rank_started_on"),
        hasTerminalDegree=bool(row.get("has_terminal_degree")),
        wantsAdvancement=row.get("advancement_opt_in"),
        advancementPreferenceChangedAt=row.get("advancement_opt_in_changed_at"),
        hasInterimReview=bool(row.get("has_interim_review")),
        tenureReduction=row.get("tenure_reduction"),
        badgerId=row.get("badger_id"),
        photoUrl=id_photo_url(row.get("badger_id")),
        mouFiles=row.get("mou_files") or [],
        leftOn=row.get("left_on"),
    ).model_dump()
