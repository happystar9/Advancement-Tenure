from datetime import datetime, timezone

from app.lib.fet_forms.letter_response import response_due_at
from app.lib.js_values import to_iso_date
from app.lib.people.review_type_label import format_review_type, resolved_target_rank
from app.lib.review_types import goes_to_board
from app.lib.table.fet_progress import fet_progress
from app.lib.table.fet_step import fet_step_fields
from app.lib.table.final_decision import has_final_decision, is_in_president_grace
from app.lib.table.overdue import is_overdue, is_review_overdue, is_review_settled
from app.lib.table.table_format import (
    academic_year_from_date,
    format_date,
    format_label,
    mou_file_fields,
    person_name,
)
from app.lib.table.table_status import (
    admin_stage,
    at_status,
    faculty_next_step,
    faculty_queue,
    faculty_status,
    faculty_track,
    faculty_track_group,
    fet_outcome,
    has_fet_team,
    in_review_label,
    is_ended_early,
    letter_response_status,
    needs_aa_approval,
    needs_annual_evaluation,
    needs_fet_team,
    needs_forwarding,
    needs_mou,
    review_status,
    review_step,
)


def _review_target(item, review=None):
    source = review or {}

    return resolved_target_rank(
        source.get("type") or source.get("reviewType") or item.get("reviewType"),
        source.get("targetRank") or source.get("target_rank") or item.get("targetRank"),
        item.get("rank"),
    )


def _expand_fields(item, review, is_faculty=False, has_fet=False, semesters=(), today=None):
    source = review or {}
    review_type = source.get("type") or source.get("reviewType")

    return {
        "fetLead": source.get("fetLeadName") or item.get("fetLeadName") or "—",
        "fetTeam": source.get("fetTeamNames") or item.get("fetTeamNames") or "—",
        "dean": item.get("deanName") or "—",
        "chair": item.get("chairName") or "—",
        "nextStep": faculty_next_step(review, semesters, today) if is_faculty else (
            review_step(review, has_fet, semesters, today) if review else "No review activity this cycle."
        ),
        "lastReviewType": format_review_type(review_type, _review_target(item, source)) if review else "—",
        "lastReviewWhen": format_date(source.get("dateStarted")),
    }


def to_faculty_table_row(item, semesters=(), today=None):
    review = item.get("latestReview")
    has_review = bool(review)
    is_needs_fet = needs_fet_team(review)
    target_rank = _review_target(item, review)
    review_type = format_label(review.get("type")) if has_review else "—"
    review_type_label = format_review_type(review.get("type"), target_rank) if has_review else "—"

    return {
        "id": str(item.get("id")),
        "reviewId": str(review.get("id")) if review and review.get("id") else None,
        "name": person_name(item.get("firstName"), item.get("lastName")),
        "photoUrl": item.get("photoUrl"),
        "badgerId": item.get("badgerId") or "—",
        "email": item.get("email"),
        "leftOn": to_iso_date(item.get("leftOn")),
        "rank": format_label(item.get("rank")),
        "department": item.get("department"),
        "division": item.get("division"),
        "track": faculty_track(item.get("tenureStatus"), item.get("employeeClass")),
        "trackGroup": faculty_track_group(item.get("tenureStatus")),
        "wantsAdvancement": item.get("wantsAdvancement"),
        "advancementPreference": (
            "Opted in" if item.get("wantsAdvancement") is True else
            "Not applying" if item.get("wantsAdvancement") is False else "Not indicated"
        ),
        "reviewType": review_type,
        "reviewTypeLabel": review_type_label,
        "targetRank": target_rank,
        "lastReview": format_date((review or {}).get("dateStarted")),
        "due": format_date((review or {}).get("dateDue")),
        "queue": faculty_queue(review, semesters, today),
        "status": faculty_status(review, semesters, today),
        "atStatus": at_status(review, semesters, today),
        "currentStep": review_step(review, semesters=semesters, today=today) if has_review else "—",
        "isOverdue": is_review_overdue(review, semesters, today),
        "hasFinalDecision": has_review and has_final_decision(review, semesters, today),
        "year": academic_year_from_date(review.get("dateStarted")) if has_review else academic_year_from_date(datetime.now(timezone.utc)),
        "isNeedsFet": is_needs_fet,
        **_expand_fields(item, review, is_faculty=True, semesters=semesters, today=today),
        **mou_file_fields(item.get("mouFiles")),
    }


def _is_complete(item, semesters, today):
    """Approved for good: by the Board, or by a President on a review that stops there once any default is final."""
    if item.get("isBotApprove"):
        return True

    is_president_approved = bool(item.get("isPresApprove")) and not goes_to_board(item.get("reviewType") or item.get("type"))

    return is_president_approved and not is_in_president_grace(item, semesters, today)


def _is_dossier_in(item):
    """A dossier with Academic Affairs or approved has met its due date; a returned one has not."""
    if item.get("aaStatus") == "returned":
        return False

    return bool(item.get("dossierSubmittedAt")) or item.get("aaStatus") in ("pending", "approved")


def _due_overdue_fields(item, response_due, is_letter_response, semesters, today):
    """Overdue flags for the dates a review row shows: its due column and its dossier due date."""
    is_settled = is_review_settled(item, semesters, today)

    if is_letter_response and response_due:
        is_due_overdue = is_overdue(response_due, is_settled or bool(item.get("isFetForward")), today)
    else:
        is_due_overdue = is_review_overdue(item, semesters, today)

    return {
        "isDueOverdue": is_due_overdue,
        "isDossierOverdue": is_overdue(item.get("dossierDue"), is_settled or _is_dossier_in(item), today),
    }


def _response_due(item):
    """The letter-response due date: the semester's week-10 Friday, or the legacy window without a calendar."""
    if not item.get("letterSentAt"):
        return None

    deadlines = item.get("deadlines") or {}

    return deadlines.get("responseDue") or response_due_at(item.get("letterSentAt"))


def to_review_table_row(item, has_fet=False, is_letter_response=False, semesters=(), today=None):
    response_due = _response_due(item)
    review_type = item.get("reviewType") or item.get("type")
    target_rank = _review_target(item)
    is_complete = _is_complete(item, semesters, today)
    is_review_late = is_review_overdue(item, semesters, today)
    is_final = has_final_decision(item, semesters, today)

    return {
        "id": str(item.get("id")),
        "facultyId": str(item.get("facultyId")),
        "name": person_name(item.get("firstName"), item.get("lastName")),
        "rank": format_label(item.get("rank")),
        "track": faculty_track(item.get("tenureStatus")),
        "photoUrl": item.get("photoUrl"),
        "email": item.get("email"),
        "department": item.get("department") if item.get("department") is not None else "—",
        "division": item.get("division") if item.get("division") is not None else "—",
        "reviewType": format_label(item.get("reviewType")),
        "reviewTypeLabel": format_review_type(review_type, target_rank),
        "targetRank": target_rank,
        "lastReview": format_date(item.get("dateStarted")),
        "due": format_date(response_due) if is_letter_response and response_due else format_date(
            item.get("dueExtendedTo") or item.get("dateDue"),
        ),
        "fetLead": item.get("fetLeadName") or "—",
        "fetTeam": item.get("fetTeamNames") or "—",
        "letter": "Complete" if item.get("hasFetLetter") else "Awaiting",
        "isLetterComplete": bool(item.get("hasFetLetter") and item.get("allFetMembersAgreed")),
        "hasComprehensiveReview": bool(item.get("hasComprehensiveReview")),
        "observationCount": item.get("observationCount") or 0,
        "unreviewedDossierCount": item.get("unreviewedDossierCount") or 0,
        "hasResponse": bool(item.get("hasResponse")),
        "hasLetterSent": bool(item.get("letterSentAt")),
        "fetProgress": fet_progress(item, semesters, today),
        # A recommendation counts once an admin records it by sending the packet; older unsent ones are ignored.
        "hasAtRecommendation": item.get("atRecommend") is not None and bool(item.get("isAtForward")),
        "isAtRecommended": bool(item.get("atRecommend")),
        "hasAtLetter": bool(item.get("hasAtLetter")),
        "isAtForward": bool(item.get("isAtForward")),
        "isProvostForward": bool(item.get("isProvostForward")),
        "hasProvostDecision": bool(item.get("provostChangedAt")),
        "isPresApprove": bool(item.get("isPresApprove")),
        "hasPresidentDecision": bool(item.get("presChangedAt")),
        "isBotApprove": bool(item.get("isBotApprove")),
        "isFetForward": bool(item.get("isFetForward")),
        "isFinished": bool(item.get("isFetForward")) or is_ended_early(item),
        "hasFinalDecision": is_final,
        "isOverdue": is_review_late,
        **_due_overdue_fields(item, response_due, is_letter_response, semesters, today),
        # The Provost and President can record a position only on a packet A&T sent on, until the review is final.
        # Ending a review early makes it final.
        "canRecord": bool(item.get("isAtForward")) and not is_final,
        "isEndedEarly": is_ended_early(item),
        "adminStage": admin_stage(item),
        "hasMou": bool(item.get("hasMou")),
        "isNeedsMou": needs_mou(item),
        **mou_file_fields(item.get("mouFiles")),
        "hasAnnualEvaluation": bool(item.get("hasAnnualEvaluation")),
        "isNeedsAnnualEvaluation": needs_annual_evaluation(item),
        "hasActionPlan": bool(item.get("hasActionPlan")),
        "actionPlanStatus": "On file" if item.get("hasActionPlan") else "None",
        "isNeedsForwarding": needs_forwarding(item),
        "aaStatus": item.get("aaStatus"),
        "isNeedsApproval": needs_aa_approval(item),
        "hasFetTeam": has_fet_team(item),
        "aaReturnNote": item.get("aaReturnNote"),
        "aaReturnNotes": item.get("aaReturnNotes") or [],
        "dueExtendedTo": format_date(item.get("dueExtendedTo")) if item.get("dueExtendedTo") else None,
        "dossierDue": item.get("dossierDue"),
        "dossierSubmittedAt": to_iso_date(item.get("dossierSubmittedAt")),
        "dossierPercent": item.get("dossierPercent") or 0,
        "status": letter_response_status(item) if is_letter_response else review_status(item, semesters, today),
        "currentStep": review_step(item, has_fet, semesters, today),
        "year": academic_year_from_date(item.get("dateStarted")),
        "inReview": in_review_label(item, is_complete),
        "fetOutcome": fet_outcome(item, semesters, today),
        "isNeedsAction": bool(item.get("letterSentAt")) and not item.get("hasResponse") if is_letter_response else (
            is_review_late or not item.get("hasFetLetter")
        ),
        **_expand_fields(item, item, has_fet=has_fet, semesters=semesters, today=today),
        **(fet_step_fields(item, item.get("deadlines"), today, semesters) if has_fet else {}),
    }
