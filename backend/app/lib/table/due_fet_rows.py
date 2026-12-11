"""Faculty the review calculations say are due for a FET review but who have no review
record yet. They are listed under "Faculty needing a FET" next to reviews without a team.
"""

from datetime import datetime, timezone

from app.lib.people.review_type_label import format_review_type, resolved_target_rank
from app.lib.review_types import FET_REVIEW_TYPES
from app.lib.table.final_decision import has_final_decision
from app.lib.table.table_format import (
    academic_year_from_date,
    format_label,
    person_name,
)
from app.lib.table.table_status import faculty_track

NEEDS_FET_STAGE = "needs-fet"


def due_review_type(eligibility, wants_advancement):
    """The FET review type the calculations call for, or None. Advancement needs an opt-in."""
    is_advancement = bool(eligibility.get("needsAdvancement")) and wants_advancement is True

    if eligibility.get("needsTenure"):
        return "advancement_+_tenure" if is_advancement else "tenure"

    if eligibility.get("needsInterim"):
        return "advancement_+_interim" if is_advancement else "interim"

    return "advancement" if is_advancement else None


def faculty_with_current_fet_review(reviews, today=None, semesters=()):
    """Faculty with an open FET review, or one started this academic year. A review ended early does not count."""
    current_year = academic_year_from_date(today or datetime.now(timezone.utc))
    faculty_ids = set()

    for review in reviews:
        if (review.get("reviewType") or review.get("type")) not in FET_REVIEW_TYPES:
            continue

        if review.get("endedEarlyAt"):
            continue

        is_open = not has_final_decision(review, semesters, today)
        is_this_year = academic_year_from_date(review.get("dateStarted")) == current_year

        if is_open or is_this_year:
            faculty_ids.add(str(review.get("facultyId")))

    return faculty_ids


def due_fet_row(person, review_type, year):
    rank = person.get("rank")
    target_rank = resolved_target_rank(review_type, current_rank=rank)

    return {
        "id": f"due-{person.get('id')}",
        "facultyId": str(person.get("id")),
        "reviewId": None,
        "name": person_name(person.get("firstName"), person.get("lastName")),
        "rank": format_label(rank),
        "track": faculty_track(person.get("tenureStatus"), person.get("employeeClass")),
        "photoUrl": person.get("photoUrl"),
        "email": person.get("email"),
        "department": person.get("department") if person.get("department") is not None else "—",
        "division": person.get("division") if person.get("division") is not None else "—",
        "dean": person.get("deanName") or "—",
        "chair": person.get("chairName") or "—",
        "reviewType": format_label(review_type),
        "reviewTypeLabel": format_review_type(review_type, target_rank),
        "targetRank": target_rank,
        "wantsAdvancement": person.get("wantsAdvancement"),
        "lastReview": "—",
        "due": "—",
        "status": "Needs a FET",
        "currentStep": "Due by the review calculations. No review has been started.",
        "nextStep": "Create an evaluation team.",
        "year": year,
        "adminStage": NEEDS_FET_STAGE,
        "isDueByCalculation": True,
        "isNeedsAction": True,
        "isFinished": False,
    }


def due_fet_rows(faculty, eligibility_for, reviews, today=None, semesters=()):
    """eligibility_for(person) returns the review_eligibility dict for one faculty member."""
    current = today or datetime.now(timezone.utc)
    year = academic_year_from_date(current)
    skip_ids = faculty_with_current_fet_review(reviews, current, semesters)
    rows = []

    for person in faculty:
        if str(person.get("id")) in skip_ids:
            continue

        review_type = due_review_type(eligibility_for(person), person.get("wantsAdvancement"))

        if review_type:
            rows.append(due_fet_row(person, review_type, year))

    return rows
