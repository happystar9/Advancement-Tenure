"""Closes a faculty member's reviews that are waiting on the Board once Banner shows the outcome.

A new rank or tenure status means the Board decided and Banner was updated, so the review
records a Board approval and leaves the admin's Review Progress page.
"""

from app.lib.review_types import BOARD_REVIEW_TYPES

BOARD_OUTCOME_FIELDS = frozenset({"rank", "tenure_status"})

CLOSE_AWAITING_BOARD_SQL = """
UPDATE review rv
SET bot_approve = TRUE, bot_changed_at = NOW(), updated_at = NOW()
FROM dossier d, review_type rt
WHERE d.id = rv.dossier_id
  AND rt.id = rv.type_id
  AND d.faculty_id = $1
  AND rt.type = ANY($2::text[])
  AND rv.at_forward IS TRUE
  AND (rv.pres_approve IS TRUE OR rv.pres_changed_at IS NOT NULL)
  AND rv.bot_approve IS NOT TRUE
  AND rv.bot_changed_at IS NULL
  AND rv.ended_early_at IS NULL
RETURNING rv.id
"""


def is_board_outcome_change(field, old_value, new_value):
    return field in BOARD_OUTCOME_FIELDS and (old_value or None) != (new_value or None)


async def close_reviews_awaiting_board(client, faculty_id):
    result = await client.query(CLOSE_AWAITING_BOARD_SQL, [faculty_id, sorted(BOARD_REVIEW_TYPES)])

    return [row["id"] for row in result.rows]
