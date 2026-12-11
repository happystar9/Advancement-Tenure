from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, owned_phrase
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.docs.viewer_docs import docs_for_viewer
from app.lib.docs.packet_dossier import copy_finished_dossier_quietly
from app.lib.docs.review_access import require_review_access
from app.lib.dossiers.aa_review import needs_aa_review, submitted_aa_status
from app.lib.dossiers.action_plan import without_expired_action_plans
from app.lib.dossiers.dossier_categories import group_dossier_categories
from app.lib.dossiers.dossier_permissions import dossier_edit_flags, require_dossier_editor
from app.lib.dossiers.dossier_requirements import dossier_progress
from app.lib.dossiers.dossier_submit import dossier_submit_error
from app.lib.dossiers.dossier_walk import faculty_walk, fet_assigned_on, letter_status
from app.lib.email.admin_emails import queue_dossier_submitted
from app.lib.dossiers.fet_review_window import (
    is_acting_as_fet,
    last_review_start,
    within_fet_window,
)
from app.lib.dossiers.landing_review_steps import landing_review_steps
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.request_ids import require_id, parse_positive_int
from app.lib.table.overdue import is_row_settled
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.banner.banner_course_repository import find_faculty_courses
from app.repositories.dossiers.dossier_contents import (
    find_dossier_categories,
    find_dossier_docs,
    find_dossier_folders,
    find_filled_category_labels,
)
from app.repositories.dossiers.dossier_cycle import faculty_has_past_dossier
from app.repositories.dossiers.dossier_lookup import (
    ensure_current_dossier,
    find_faculty_by_id,
    find_latest_dossier,
    mark_dossier_submitted,
)
from app.repositories.dossiers.dossier_walk_repository import (
    find_faculty_reviews,
    find_submitted_observations,
    to_review,
)
from app.repositories.dossiers.submit_review import submit_review_type
from app.repositories.fet_teams.fet_review_map import to_roster_member
from app.repositories.fet_teams.fet_review_repository import find_fet_roster


def aa_fields(dossier, current, review_type=None):
    aa_status = dossier.get("aaStatus") if dossier else None

    return {
        # A dossier submitted before its FET exists has no review yet, but its status still says it needs one.
        "needsAaReview": bool(aa_status) or needs_aa_review(review_type or (current["type"] if current else None)),
        "aaStatus": aa_status,
        "aaDecidedAt": dossier.get("aaDecidedAt") if dossier else None,
        "aaReturnNote": dossier.get("aaReturnNote") if aa_status == "returned" else None,
        "aaReturnNotes": (dossier.get("aaReturnNotes") or []) if dossier else [],
        "dueExtendedTo": dossier.get("dueExtendedTo") if dossier else None,
    }


async def handle_get_dossier(req):
    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    await require_review_access(req, faculty_id)

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    dossier = await ensure_current_dossier(faculty_id)

    dossier_id = dossier["id"] if dossier else None

    is_submitted = bool(dossier and dossier.get("submittedAt"))

    folders = await find_dossier_folders(dossier_id) if dossier_id else []
    category_rows = await find_dossier_categories()
    docs = without_expired_action_plans(
        await find_dossier_docs(dossier_id) if dossier_id else [],
        category_rows,
    )
    docs = await docs_for_viewer(req, faculty_id, docs)

    faculty_name = (
        f"{faculty['firstName']} {faculty['lastName']}"
        if faculty.get("firstName") and faculty.get("lastName")
        else None
    )

    reviews = await find_faculty_reviews(faculty_id)

    if is_acting_as_fet(req):
        docs, reviews = within_fet_window(docs, reviews, category_rows)

    current = next(
        (
            review
            for review in reviews
            if review["dossier_id"] == dossier_id
        ),
        None,
    )

    roster_rows = (
        await find_fet_roster([current["id"]])
        if current and current["has_fet"]
        else []
    )
    semesters = await load_academic_semesters() if current else []
    deadlines = review_deadlines(current, semesters)
    walk = faculty_walk(
        current,
        is_submitted=is_submitted,
        deadlines=deadlines,
        aa_status=dossier.get("aaStatus") if dossier else None,
        semesters=semesters,
    )
    review_type = None if is_submitted else await submit_review_type(faculty_id, current)

    observations = []

    for review in reviews:
        observations.extend(
            {
                **item,
                "reviewId": review["id"],
                "reviewType": review["type"],
            }
            for item in await find_submitted_observations(review["id"])
        )

    categories = group_dossier_categories(category_rows, docs, folders)
    progress = dossier_progress(categories)
    fet_team = [to_roster_member(row) for row in roster_rows]
    current_letter_status = letter_status(current)

    return {
        "status": 200,
        "json": {
            "facultyId": faculty_id,
            "facultyName": faculty_name,
            "dossierId": dossier_id,
            "submittedAt": dossier.get("submittedAt") if dossier else None,
            "needsCycleChoice": bool(dossier and dossier.get("needsCycleChoice")),
            **dossier_edit_flags(req, faculty_id, dossier.get("aaStatus") if dossier else None),
            **aa_fields(dossier, current, review_type),
            "isFetReviewDue": bool(review_type),
            "hasPastDossier": await faculty_has_past_dossier(faculty_id, dossier_id),
            "hasFet": bool(current and current["has_fet"]),
            "fetAssignedOn": fet_assigned_on(current),
            "fetTeam": fet_team,
            "deadlines": deadlines,
            "categories": categories,
            "progress": progress,
            "reviewSteps": landing_review_steps(
                walk=walk,
                progress=progress,
                is_submitted=is_submitted,
                letter_status=current_letter_status,
                fet_team=fet_team,
                deadlines=deadlines,
                is_settled=is_row_settled(current, semesters),
            ),
            "walk": walk,
            "observations": observations,
            "isLetterShared": bool(
                current and current["lor_sent_candidate"]
            ),
            "letterStatus": current_letter_status,
            "reviews": [
                to_review(
                    row,
                    row["dossier_id"] == dossier_id,
                )
                for row in reviews
            ],
        },
    }


async def handle_get_dossier_courses(req):
    """Courses come from the last Banner pull, never from Banner directly."""
    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    await require_review_access(req, faculty_id)

    if is_acting_as_fet(req):
        courses = await find_faculty_courses(faculty_id, last_review_start(await find_faculty_reviews(faculty_id)))
    else:
        courses = await find_faculty_courses(faculty_id)

    return {"status": 200, "json": {"facultyId": faculty_id, "courses": courses}}


async def handle_post_dossier_submit(req):
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    await require_dossier_editor(req, faculty_id)

    dossier = await find_latest_dossier(faculty_id)
    reviews = await find_faculty_reviews(faculty_id)
    current = next((review for review in reviews if dossier and review["dossier_id"] == dossier["id"]), None)
    filled_labels = await find_filled_category_labels(dossier["id"]) if dossier else []
    is_submitted = bool(dossier and dossier.get("submittedAt"))
    review_type = None if is_submitted else await submit_review_type(faculty_id, current)
    error = dossier_submit_error(
        is_submitted=is_submitted,
        has_fet_review=bool(review_type),
        filled_labels=filled_labels,
    )

    if error:
        raise HttpError(409, error)

    if dossier is None:
        raise HttpError(404, "Dossier not found")

    # Submitting never starts a review. The review starts when an admin makes the FET,
    # and Academic Affairs cannot send the dossier on until then.
    aa_status = submitted_aa_status(review_type)
    submitted_at = await mark_dossier_submitted(dossier["id"], aa_status)

    if not submitted_at:
        raise HttpError(409, "This dossier has already been submitted")

    # Reviews that skip Academic Affairs approval are finished as soon as they are submitted.
    if not aa_status:
        await copy_finished_dossier_quietly(dossier["id"])

    faculty = await find_faculty_by_id(faculty_id)

    def summarize(actor):
        return action_summary(
            actor,
            "submitted",
            owned_phrase(actor, faculty_id, to_person_name(faculty), "dossier")
            + (" to Academic Affairs" if aa_status else ""),
        )

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "dossier",
            "rowId": dossier["id"],
            "summary": summarize,
        },
    )

    if aa_status:
        await queue_dossier_submitted(faculty, review_type, dossier["id"], submitted_at)

    semesters = await load_academic_semesters()
    deadlines = review_deadlines(current, semesters)

    return {
        "status": 200,
        "json": {
            "dossierId": dossier["id"],
            "submittedAt": submitted_at,
            "aaStatus": aa_status,
            "hasFet": bool(current and current["has_fet"]),
            "walk": faculty_walk(
                current, is_submitted=True, deadlines=deadlines, aa_status=aa_status, semesters=semesters,
            ),
        },
    }
