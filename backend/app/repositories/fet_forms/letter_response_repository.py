import asyncio

from app.db import query
from app.lib.fet_forms.letter_response import (
    can_view_response,
    to_letter_responses_payload,
    to_response_dto,
)
from app.lib.fet_forms.response_versions import (
    current_versions,
    has_submitted_version,
    is_earlier_letter_response,
)
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.table.overdue import is_overdue, is_review_settled
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.fet_forms.review_packet_repository import find_packet_lock_reason
from app.repositories.row_values import prop

RESPONSE_SQL = """
  SELECT
    resp.id,
    convert_from(resp.content, 'UTF8') AS content,
    resp.is_submitted,
    resp.created_at,
    resp.updated_at,
    resp.created_by_faculty_id,
    TRIM(author.first_name || ' ' || author.last_name) AS author_name
  FROM response resp
  JOIN faculty author ON author.id = resp.created_by_faculty_id
  JOIN doc_review dr ON dr.response_id = resp.id
  WHERE dr.review_id = $1
    AND resp.superseded_at IS NULL
  GROUP BY
    resp.id,
    resp.content,
    resp.is_submitted,
    resp.created_at,
    resp.updated_at,
    resp.created_by_faculty_id,
    author.first_name,
    author.last_name
  ORDER BY resp.updated_at DESC, resp.id DESC
"""


async def find_attachments(response_id):
    result = await query(
        """SELECT
        doc.id AS doc_id,
        doc.name AS doc_name,
        doc.updated_at
     FROM doc_review dr
     JOIN doc ON doc.id = dr.doc_id
     WHERE dr.response_id = $1
       AND dr.doc_id IS NOT NULL
     ORDER BY doc.updated_at DESC, doc.id DESC""",
        [response_id],
    )

    return result.rows


async def find_responses_by_review_id(review_id):
    result = await query(RESPONSE_SQL, [review_id])
    rows = []

    for row in result.rows:
        rows.append({
            **row,
            "attachments": await find_attachments(row["id"]),
        })

    return rows


async def find_submitted_response_authors(review_id):
    result = await query(
        """SELECT DISTINCT resp.created_by_faculty_id
     FROM response resp
     JOIN doc_review dr ON dr.response_id = resp.id
     WHERE dr.review_id = $1
       AND resp.is_submitted = TRUE
       AND resp.superseded_at IS NULL""",
        [review_id],
    )

    return result.rows


async def find_own_response(review_id, faculty_id):
    result = await query(
        """SELECT
        resp.id,
        convert_from(resp.content, 'UTF8') AS content,
        resp.is_submitted,
        resp.created_at,
        resp.updated_at,
        resp.created_by_faculty_id,
        TRIM(author.first_name || ' ' || author.last_name) AS author_name
     FROM response resp
     JOIN faculty author ON author.id = resp.created_by_faculty_id
     JOIN doc_review dr ON dr.response_id = resp.id
     WHERE dr.review_id = $1
       AND resp.created_by_faculty_id = $2
       AND resp.superseded_at IS NULL
     ORDER BY resp.id DESC
     LIMIT 1""",
        [review_id, faculty_id],
    )

    row = result.rows[0] if result.rows else None

    if not row:
        return None

    return {
        **row,
        "attachments": await find_attachments(row["id"]),
    }


async def find_own_response_states(faculty_id):
    result = await query(
        """SELECT DISTINCT ON (dr.review_id)
        dr.review_id,
        resp.is_submitted,
        resp.updated_at
     FROM response resp
     JOIN doc_review dr ON dr.response_id = resp.id
     WHERE resp.created_by_faculty_id = $1
       AND resp.superseded_at IS NULL
     ORDER BY dr.review_id, resp.id DESC""",
        [faculty_id],
    )

    return {str(row["review_id"]): row for row in result.rows}


async def find_own_previous_responses(review_id, faculty_id):
    result = await query(
        """SELECT
        resp.id,
        convert_from(resp.content, 'UTF8') AS content,
        resp.is_submitted,
        resp.created_at,
        resp.updated_at,
        resp.superseded_at,
        resp.created_by_faculty_id,
        TRIM(author.first_name || ' ' || author.last_name) AS author_name
     FROM response resp
     JOIN faculty author ON author.id = resp.created_by_faculty_id
     JOIN doc_review dr ON dr.response_id = resp.id AND dr.doc_id IS NULL
     WHERE dr.review_id = $1
       AND resp.created_by_faculty_id = $2
       AND resp.superseded_at IS NOT NULL
     ORDER BY resp.superseded_at DESC, resp.id DESC""",
        [review_id, faculty_id],
    )

    return [
        {**row, "attachments": await find_attachments(row["id"])}
        for row in result.rows
    ]


def visible_responses(rows, review, viewer_kind, actor_id):
    result = []

    for row in current_versions(rows):
        item = to_response_dto(row, review)

        if can_view_response(
            viewer_kind,
            prop(item, "authorRole"),
            str(prop(item, "authorId")) == str(actor_id),
            prop(item, "isSubmitted"),
        ):
            result.append(item)

    return result


async def load_letter_responses(review, viewer_kind, can_write, actor_id):
    rows, mine_row, previous_rows, packet_lock_reason = await asyncio.gather(
        find_responses_by_review_id(prop(review, "id")),
        find_own_response(prop(review, "id"), actor_id),
        find_own_previous_responses(prop(review, "id"), actor_id),
        find_packet_lock_reason(prop(review, "id")),
    )
    semesters = await load_academic_semesters()
    deadlines = review_deadlines(review, semesters)
    is_settled = is_review_settled(prop(review, "decision") or {}, semesters)
    has_submitted = has_submitted_version(rows, actor_id)
    is_done = packet_lock_reason is not None or has_submitted or is_settled
    previous = [
        {
            **to_response_dto(row, review),
            "isEarlierLetter": is_earlier_letter_response(row.get("superseded_at"), prop(review, "lorRevisedAt")),
        }
        for row in previous_rows
    ]

    return to_letter_responses_payload(
        review=review,
        viewer_kind=viewer_kind,
        can_write=can_write,
        responses=visible_responses(rows, review, viewer_kind, actor_id),
        mine=to_response_dto(mine_row, review) if mine_row else None,
        due_at=deadlines["responseDue"],
        previous=previous,
        has_submitted=has_submitted,
        packet_lock_reason=packet_lock_reason,
        is_due_overdue=is_overdue(deadlines["responseDue"], is_done),
        is_due_passed=is_overdue(deadlines["responseDue"]),
    )
