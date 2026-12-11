"""Faculty who left the college: faculty.left_on is set. Someone who left but still
holds staff access keeps getting the email that access brings."""

from app.db import query

DEPARTED_ONLY_SQL = """
EXISTS (
    SELECT 1 FROM faculty f
    WHERE LOWER(f.email) = LOWER({email}) AND f.left_on IS NOT NULL
) AND NOT EXISTS (
    SELECT 1 FROM staff s
    JOIN staff_role sr ON sr.staff_id = s.id AND sr.revoked_at IS NULL
    WHERE LOWER(s.email) = LOWER({email})
)"""

IS_DEPARTED_EMAIL_SQL = f"SELECT {DEPARTED_ONLY_SQL.format(email='$1')} AS is_departed"

SET_LEFT_SQL = "UPDATE faculty SET left_on = CURRENT_DATE WHERE id = $1 AND left_on IS NULL"

CLEAR_LEFT_SQL = "UPDATE faculty SET left_on = NULL WHERE id = $1"

SKIP_PENDING_EMAILS_SQL = f"""
UPDATE email_message m
SET status = 'skipped'
FROM faculty person
WHERE person.id = $1
  AND m.status = 'pending'
  AND m.recipient_email = LOWER(person.email)
  AND {DEPARTED_ONLY_SQL.format(email='person.email')}
"""


async def is_departed_email(email, client=None):
    """True when this address belongs only to a faculty member who left."""
    run_query = client.query if client else query
    result = await run_query(IS_DEPARTED_EMAIL_SQL, [email])

    return bool(result.rows[0]["is_departed"])


async def mark_left(client, faculty_id):
    """Marks them as left today. Emails still waiting for them are skipped."""
    await client.query(SET_LEFT_SQL, [faculty_id])
    await client.query(SKIP_PENDING_EMAILS_SQL, [faculty_id])


async def mark_returned(client, faculty_id):
    await client.query(CLEAR_LEFT_SQL, [faculty_id])
