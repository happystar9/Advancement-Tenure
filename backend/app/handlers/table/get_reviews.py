from app.handlers.table.table_viewer import load_table_viewer
from app.lib.auth.acting import acting_from_request
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.people.tenure_status import is_reviewed_faculty
from app.lib.table.advancement_rows import (
    advancement_projected_rows,
    current_advancement_rows,
    with_advancement_tags,
    year_advancement_rows,
)
from app.lib.table.due_fet_rows import NEEDS_FET_STAGE, due_fet_rows, faculty_with_current_fet_review
from app.lib.table.needs_fet_years import current_rows, projected_rows, year_options, year_rows
from app.lib.table.letter_queue import letter_queue_fields
from app.lib.table.table_filters import apply_table_filters, apply_viewer_scope, without_viewer
from app.lib.table.table_format import without_mou_files
from app.lib.table.table_rows import to_review_table_row
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.fet_forms.letter_response_repository import (
    find_own_response_states,
)
from app.repositories.people.faculty_repository import (
    faculty_eligibility,
    find_all_faculty,
)
from app.repositories.review_folder_grants import open_review_ids
from app.repositories.table.response_progress_repository import find_response_progress
from app.repositories.table.review_repository import find_all_reviews

REVIEW_FILTER = {
    "searchKeys": [
        "name",
        "rank",
        "department",
        "division",
        "dean",
        "reviewType",
        "reviewTypeLabel",
        "fetLead",
        "letter",
        "status",
        "due",
        "currentStep",
        "inReview",
        "fetStepLabel",
    ],
    "selectKeys": ["department", "division", "dean", "reviewType", "fetStep", "pace", "actionPlanStatus"],
}

# Past FET teams span every academic year, so year and outcome are plain select filters.
# Faculty needing a FET pick their rows by year before filtering; no year means "Current".
NEEDS_FET_FILTER = {
    **REVIEW_FILTER,
    "selectKeys": [*REVIEW_FILTER["selectKeys"], "year", "advancement"],
}

PAST_FET_FILTER = {
    **REVIEW_FILTER,
    "selectKeys": [*REVIEW_FILTER["selectKeys"], "year", "fetOutcome"],
}


def _with_deadlines(item, deadlines):
    return {**item, "dossierDue": deadlines["dossierDue"], "deadlines": deadlines}


async def _needs_fet_table_rows(reviews, review_rows, year, has_advancement=False):
    """(rows, year choices). No year: everyone waiting now. A year: everyone up for review then.
    has_advancement adds everyone eligible for advancement, tagged with their opt-in choice."""
    semesters = await load_academic_semesters()
    faculty = [person for person in await find_all_faculty() if is_reviewed_faculty(person)]
    projected = projected_rows(faculty, reviews, semesters)
    advancement = advancement_projected_rows(faculty, reviews, semesters) if has_advancement else []
    years = year_options(review_rows, [*projected, *advancement])

    if year:
        rows = year_rows(review_rows, projected, year)
        rows = [*rows, *year_advancement_rows(rows, advancement, year)]
    else:
        due = due_fet_rows(faculty, lambda person: faculty_eligibility(person, semesters), reviews, semesters=semesters)
        rows = current_rows(review_rows, due, projected)
        open_ids = faculty_with_current_fet_review(reviews, semesters=semesters)
        rows = [*rows, *current_advancement_rows(rows, advancement, open_ids)]

    if has_advancement:
        rows = with_advancement_tags(rows, faculty, semesters)

    return rows, years


async def handle_get_reviews(req):
    type_value = req.query.get("type") if isinstance(req.query.get("type"), str) else None
    types_value = req.query.get("types") if isinstance(req.query.get("types"), str) else ""
    has_fet = req.query.get("hasFet") == "true"
    is_letter_response = req.query.get("isLetterResponse") == "true"
    mark_in_review = req.query.get("inReviewFlag") == "true"
    stage = req.query.get("stage") if isinstance(req.query.get("stage"), str) else ""
    is_needs_mou = req.query.get("needsMou") == "true"
    is_needs_annual_evaluation = req.query.get("needsAnnualEvaluation") == "true"
    is_current_review = req.query.get("currentReview") == "true"
    is_needs_forwarding = req.query.get("needsForwarding") == "true"
    is_needs_approval = req.query.get("needsApproval") == "true"
    is_past_fet = req.query.get("pastFet") == "true"
    is_current_fet = req.query.get("currentFet") == "true"
    acting = acting_from_request(req)
    viewer = await load_table_viewer(acting, open_review_ids)
    reviews = await find_all_reviews(
        type=type_value,
        types=[item.strip() for item in types_value.split(",") if item.strip()],
    )
    semesters = await load_academic_semesters() if reviews else []
    reviews = [
        _with_deadlines(item, review_deadlines(item, semesters))
        for item in reviews
    ]
    scoped = (
        [item for item in reviews if item.get("fetLeadName") or item.get("fetTeamNames")]
        if has_fet
        else reviews
    )

    table_rows = [
        to_review_table_row(item, has_fet=has_fet, is_letter_response=is_letter_response, semesters=semesters)
        for item in scoped
    ]

    needs_fet_years = []

    if stage == NEEDS_FET_STAGE:
        requested_year = req.query.get("year") if isinstance(req.query.get("year"), str) else ""
        table_rows, needs_fet_years = await _needs_fet_table_rows(
            reviews,
            table_rows,
            requested_year,
            has_advancement=acting["role_name"] == "admin",
        )

    if is_letter_response:
        own_responses = await find_own_response_states(acting["faculty_id"]) if acting["faculty_id"] else {}
        progress = await find_response_progress()
        table_rows = [
            {
                **row,
                **letter_queue_fields(
                    item,
                    acting["role_name"],
                    own_responses.get(row["id"]),
                    progress.get(row["id"]),
                ),
            }
            for item, row in zip(scoped, table_rows)
        ]

    rows = apply_viewer_scope(table_rows, viewer, "facultyId")

    if acting["role_name"] != "admin":
        rows = without_mou_files(rows)

    if req.query.get("excludeSelf") == "true":
        rows = without_viewer(rows, acting["faculty_id"], "facultyId")

    # The needs-FET rows are already picked for the chosen year.
    if stage and stage != NEEDS_FET_STAGE:
        rows = [row for row in rows if row.get("adminStage") == stage]

    if is_needs_mou:
        rows = [row for row in rows if row.get("isNeedsMou")]

    if is_needs_annual_evaluation:
        rows = [row for row in rows if row.get("isNeedsAnnualEvaluation")]

    if is_current_review:
        rows = [row for row in rows if row.get("adminStage")]

    if is_needs_forwarding:
        rows = [row for row in rows if row.get("isNeedsForwarding")]

    if is_needs_approval:
        rows = [row for row in rows if row.get("isNeedsApproval")]

    if is_past_fet:
        rows = [row for row in rows if row.get("hasFinalDecision")]

    if is_current_fet:
        rows = [row for row in rows if not row.get("hasFinalDecision")]
    if mark_in_review:
        for row in rows:
            row["isNeedsAction"] = row.get("inReview") == "In review"

    filter_options = (
        PAST_FET_FILTER if is_past_fet
        else NEEDS_FET_FILTER if stage == NEEDS_FET_STAGE
        else REVIEW_FILTER
    )
    # A missing FET is still missing whatever year the review started in.
    query = {**req.query, "allYears": "true"} if stage == NEEDS_FET_STAGE else req.query

    result = apply_table_filters(rows, query, filter_options)

    if stage == NEEDS_FET_STAGE:
        result["year"] = needs_fet_years

    return {"status": 200, "json": result}
