import logging

from app.db import query, with_transaction
from app.errors import HttpError
from app.lib.audit.record_audit import record_audit
from app.lib.fet_forms.ended_access import members_pending_message
from app.lib.fet_forms.form_d import (
    all_members_acknowledged,
    to_acknowledgment_dto,
)
from app.lib.fet_forms.form_pdf_refresh import refresh_fet_packet_pdfs
from app.lib.fet_forms.recommendation_letter import all_members_agreed, to_agreement_dto
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.fet_forms.review_form_access import (
    require_recommendation_letter_writer,
    require_review_reader,
)
from app.lib.request_ids import require_id
from app.lib.table.overdue import is_overdue
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_by_review_id as find_comprehensive,
)
from app.repositories.fet_forms.course_observation_repository import (
    find_by_review_id as find_observations,
)
from app.repositories.fet_forms.form_d_acknowledgment_repository import (
    find_form_d_acknowledgments,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_by_review_id as find_letter,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_letter_agreements,
)
from app.repositories.fet_forms.review_packet_repository import find_packet_submitted
from app.lib.email.review_notifications import notify_packet_sent_to_at

logger = logging.getLogger("app")


async def packet_state(review_id):
    is_submitted = await find_packet_submitted(review_id)

    if is_submitted is None:
        raise HttpError(404, "Review not found")

    return {"isSubmitted": is_submitted}


async def handle_get_packet(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    await require_review_reader(req, review_id)

    return {"status": 200, "json": await packet_state(review_id)}


async def handle_post_packet(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_recommendation_letter_writer(req, review_id)
    current = await packet_state(review_id)

    if current["isSubmitted"]:
        return {"status": 200, "json": current}

    letter = await find_letter(review_id)
    agreements = await find_letter_agreements(review_id)
    acknowledgments = await find_form_d_acknowledgments(review_id)
    observations = await find_observations(review_id)
    comprehensive = await find_comprehensive(review_id)
    submitted_observations = [
        item for item in observations if item.get("status") == "submitted"
    ]

    if not letter:
        raise HttpError(409, "Upload the letter before submitting the packet")

    agreement_dtos = [to_agreement_dto(item) for item in agreements]

    if not all_members_agreed(agreement_dtos):
        raise HttpError(409, members_pending_message(
            "All FET members must agree or disagree with the letter before the packet can be submitted",
            agreement_dtos,
        ))

    if not is_letter_shared_with_everyone(access["review"]):
        raise HttpError(409, "Share the letter with the candidate, chair and dean before submitting the packet")

    if len(submitted_observations) < 1:
        raise HttpError(409, "Submit at least one course observation before the packet")

    if not comprehensive or comprehensive.get("status") != "submitted":
        raise HttpError(409, "Submit the comprehensive review before the packet")
    responses = await query(
        """
        SELECT
            EXISTS (
                SELECT 1
                FROM doc_review dr
                JOIN response resp ON resp.id = dr.response_id
                WHERE dr.review_id = rv.id
                  AND resp.is_submitted = TRUE
                  AND resp.superseded_at IS NULL
                  AND resp.created_by_faculty_id = d.faculty_id
            ) AS candidate_response,

            EXISTS (
                SELECT 1
                FROM doc_review dr
                JOIN response resp ON resp.id = dr.response_id
                JOIN faculty_office chair_office ON chair_office.faculty_id = resp.created_by_faculty_id
                  AND chair_office.office = 'department_chair'
                  AND chair_office.ended_on IS NULL
                WHERE dr.review_id = rv.id
                  AND resp.is_submitted = TRUE
                  AND resp.superseded_at IS NULL
                  AND chair_office.department = candidate.department
            ) AS chair_response,

            EXISTS (
                SELECT 1
                FROM doc_review dr
                JOIN response resp ON resp.id = dr.response_id
                JOIN faculty_office dean_office ON dean_office.faculty_id = resp.created_by_faculty_id
                  AND dean_office.office = 'division_dean'
                  AND dean_office.ended_on IS NULL
                WHERE dr.review_id = rv.id
                  AND resp.is_submitted = TRUE
                  AND resp.superseded_at IS NULL
                  AND dean_office.division = candidate.division
            ) AS dean_response

        FROM review rv
        JOIN dossier d ON d.id = rv.dossier_id
        JOIN faculty candidate ON candidate.id = d.faculty_id
        WHERE rv.id = $1
        """,
        [review_id],
    )

    response_status = responses.rows[0]

    deadlines = review_deadlines(access["review"], await load_academic_semesters())
    if not responses_allow_packet_submit(response_status, deadlines["responseDue"]):
        raise HttpError(
            409,
            "Wait for responses to this letter, or until the response due date has passed",
        )

    acknowledgment_dtos = [to_acknowledgment_dto(item) for item in acknowledgments]

    if not all_members_acknowledged(acknowledgment_dtos):
        raise HttpError(409, members_pending_message(
            "All FET members must agree or disagree with the comprehensive review before the packet can be submitted",
            acknowledgment_dtos,
        ))

    actor_id = access["actor"]["id"]

    # Saving a PDF on submit can fail quietly; the packet only goes forward once every form has one.
    try:
        await refresh_fet_packet_pdfs(review_id)
    except Exception as error:
        logger.exception("Could not save the packet form PDFs for review %s", review_id)
        raise HttpError(
            502,
            "Could not save the form PDFs to SharePoint. Try submitting the packet again.",
        ) from error

    async def write_packet(client):
        await client.query(
            """UPDATE review
               SET fet_forward = TRUE,
                   fet_forward_changed_at = NOW(),
                   updated_at = NOW(),
                   updated_by_faculty_id = $2,
                   updated_by_staff_id = NULL
               WHERE id = $1""",
            [review_id, actor_id],
        )

    await with_transaction(write_packet)

    def summarize(who):
        return f"{who['personName']} submitted the final FET packet."

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "review",
            "rowId": review_id,
            "summary": summarize,
        },
    )

    await notify_packet_sent_to_at(review_id)

    return {"status": 200, "json": {"isSubmitted": True}}


def is_letter_shared_with_everyone(review):
    """The candidate, chair and dean each have the current letter, so each has had a response window."""
    review = review or {}

    return bool(
        review.get("lorSentAt")
        and review.get("lorSentCandidate")
        and review.get("lorSentChair")
        and review.get("lorSentDean")
    )


def responses_allow_packet_submit(response_status, due_at, today=None):
    """All three office responses are in, or the response due date has passed (from the next day, school time)."""
    if (
        response_status["candidate_response"]
        and response_status["chair_response"]
        and response_status["dean_response"]
    ):
        return True

    return is_overdue(due_at, today=today)
