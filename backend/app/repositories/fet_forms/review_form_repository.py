from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.fet_forms.step_due_extensions import step_due_extensions
from app.lib.people.review_type_label import resolved_target_rank
from app.lib.table.final_decision import decision_fields


class AssignmentRole(BaseModel):
    id: Any
    roleName: Any


async def find_assignment_roles(review_id, faculty_id):
    result = await query(
        """SELECT fr.id, r.name AS role_name
     FROM fac_review fr
     JOIN role r ON r.id = fr.role_id
     WHERE fr.review_id = $1
       AND fr.fac_id = $2
       AND fr.removed_at IS NULL
       AND fr.access_ends_at > NOW()""",
        [review_id, faculty_id],
    )

    return [
        AssignmentRole(id=row["id"], roleName=row["role_name"]).model_dump()
        for row in result.rows
    ]


async def find_ended_assignment_role_names(review_id, faculty_id):
    """Role names the faculty member still holds on the review (not removed) whose access window has ended."""
    result = await query(
        """SELECT r.name AS role_name
     FROM fac_review fr
     JOIN role r ON r.id = fr.role_id
     WHERE fr.review_id = $1
       AND fr.fac_id = $2
       AND fr.removed_at IS NULL
       AND NOT COALESCE(fr.access_ends_at > NOW(), FALSE)""",
        [review_id, faculty_id],
    )

    return [row["role_name"] for row in result.rows]


async def find_category_id_by_label(label):
    result = await query(
        "SELECT id FROM dossier_category WHERE label = $1",
        [label],
    )

    if not result.rows:
        return None

    return result.rows[0].get("id")


class ReviewFormContext(BaseModel):
    id: Any
    dateStarted: Any = None
    # The FET packet due date; its semester sets the week-10 response deadline.
    dateDue: Any = None
    dueExtendedTo: Any = None
    dueExtensions: Any = None
    reviewType: Any
    targetRank: Any = None
    dossierId: Any
    aaStatus: Any = None
    candidateId: Any
    candidateDepartment: Any
    candidateDivision: Any
    candidateName: Any
    lorSentAt: Any
    lorRevisedAt: Any = None
    lorSentCandidate: bool
    lorSentChair: bool
    lorSentDean: bool
    chairId: Any
    chairName: Any
    deanId: Any
    deanName: Any
    # has_final_decision's fields, so callers can tell whether the review is settled.
    decision: Any = None


async def find_review_form_context(review_id):
    result = await query(
        """SELECT
        rv.id,
        rv.date_started,
        rv.date_due,
        d.due_extended_to,
        rv.letter_due_extended_to,
        rv.response_due_extended_to,
        rv.packet_due_extended_to,
        rt.type AS review_type,
        rv.target_rank,
        cand.rank AS candidate_rank,
        d.id AS dossier_id,
        d.aa_status,
        d.faculty_id AS candidate_id,
        cand.department AS candidate_department,
        cand.division AS candidate_division,
        TRIM(cand.first_name || ' ' || cand.last_name) AS candidate_name,
        rv.lor_sent_at,
        rv.lor_revised_at,
        rv.lor_sent_candidate,
        rv.lor_sent_chair,
        rv.lor_sent_dean,
        rv.at_forward,
        rv.at_changed_at,
        rv.pres_approve,
        rv.pres_changed_at,
        rv.bot_approve,
        rv.bot_changed_at,
        rv.ended_early_at,
        chair.id AS chair_id,
        TRIM(chair.first_name || ' ' || chair.last_name) AS chair_name,
        dean.id AS dean_id,
        TRIM(dean.first_name || ' ' || dean.last_name) AS dean_name
     FROM review rv
     JOIN review_type rt ON rt.id = rv.type_id
     LEFT JOIN dossier d ON d.id = rv.dossier_id
     LEFT JOIN faculty cand ON cand.id = d.faculty_id
     LEFT JOIN LATERAL (
       SELECT ch.id, ch.first_name, ch.last_name
       FROM faculty_office chair_office
       JOIN faculty ch ON ch.id = chair_office.faculty_id
       WHERE chair_office.office = 'department_chair'
         AND chair_office.ended_on IS NULL
         AND chair_office.department = cand.department
       LIMIT 1
     ) chair ON TRUE
     LEFT JOIN LATERAL (
       SELECT dn.id, dn.first_name, dn.last_name
       FROM faculty_office dean_office
       JOIN faculty dn ON dn.id = dean_office.faculty_id
       WHERE dean_office.office = 'division_dean'
         AND dean_office.ended_on IS NULL
         AND dean_office.division = cand.division
       LIMIT 1
     ) dean ON TRUE
     WHERE rv.id = $1""",
        [review_id],
    )

    row = result.rows[0] if result.rows else None

    if not row:
        return None

    return ReviewFormContext(
        id=row["id"],
        dateStarted=row.get("date_started"),
        dateDue=row.get("date_due"),
        dueExtendedTo=row.get("due_extended_to"),
        dueExtensions=step_due_extensions(row),
        reviewType=row["review_type"],
        targetRank=resolved_target_rank(
            row["review_type"],
            row.get("target_rank"),
            row.get("candidate_rank"),
        ),
        dossierId=row["dossier_id"],
        aaStatus=row.get("aa_status"),
        candidateId=row["candidate_id"],
        candidateDepartment=row["candidate_department"],
        candidateDivision=row["candidate_division"],
        candidateName=row["candidate_name"] or "",
        lorSentAt=row["lor_sent_at"],
        lorRevisedAt=row.get("lor_revised_at"),
        lorSentCandidate=bool(row["lor_sent_candidate"]),
        lorSentChair=bool(row["lor_sent_chair"]),
        lorSentDean=bool(row["lor_sent_dean"]),
        chairId=row["chair_id"],
        chairName=row["chair_name"] or "",
        deanId=row["dean_id"],
        deanName=row["dean_name"] or "",
        decision=decision_fields(row),
    ).model_dump()
