from app.db import query

INSERT_MESSAGE_SQL = """INSERT INTO email_message
    (dedupe_key, email_code, kind, delivery, recipient_email, recipient_name, review_id, subject, content)
VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
ON CONFLICT (dedupe_key) DO NOTHING
RETURNING id"""

PENDING_IMMEDIATE_SQL = """SELECT id, recipient_email, subject, content
FROM email_message
WHERE status = 'pending' AND delivery = 'immediate'
ORDER BY created_at, id
LIMIT $1"""

PENDING_SUMMARY_SQL = """SELECT id, recipient_email, recipient_name, kind, subject, content
FROM email_message
WHERE status = 'pending' AND delivery = 'summary' AND created_at < $1
ORDER BY recipient_email, kind DESC, created_at, id"""


async def insert_message(message, client=None):
    """Queues one email. Returns its id, or None when the same email was already queued."""
    run_query = client.query if client else query
    result = await run_query(INSERT_MESSAGE_SQL, [
        message["dedupeKey"],
        message["emailCode"],
        message["kind"],
        message["delivery"],
        message["recipientEmail"],
        message.get("recipientName"),
        message.get("reviewId"),
        message["subject"],
        message["content"],
    ])

    return result.rows[0]["id"] if result.rows else None


async def find_pending_immediate(limit):
    return (await query(PENDING_IMMEDIATE_SQL, [limit])).rows


async def find_pending_summary(before):
    """Summary emails queued before `before`, grouped by recipient in the order the
    summary lists them: reminders first, then notifications."""
    return (await query(PENDING_SUMMARY_SQL, [before])).rows


async def mark_message_sent(message_id):
    await query(
        "UPDATE email_message SET status = 'sent', sent_at = NOW(), last_error = NULL WHERE id = $1",
        [message_id],
    )


async def mark_message_failed(message_id, error, max_attempts):
    """Counts a failed try. The email stays pending for another try until max_attempts."""
    await query(
        """UPDATE email_message
           SET attempts = attempts + 1,
               last_error = $2,
               status = CASE WHEN attempts + 1 >= $3 THEN 'failed' ELSE 'pending' END
           WHERE id = $1""",
        [message_id, str(error)[:500], max_attempts],
    )


async def skip_pending_messages():
    """Marks everything waiting as skipped. Used while sending is turned off, so turning
    it back on never sends a backlog."""
    result = await query("UPDATE email_message SET status = 'skipped' WHERE status = 'pending'")

    return result.rowCount


async def claim_summary_run(run_date):
    """True for the one backend instance that starts today's summary run."""
    result = await query(
        "INSERT INTO email_summary_run (run_date) VALUES ($1) ON CONFLICT (run_date) DO NOTHING RETURNING run_date",
        [run_date],
    )

    return bool(result.rows)


async def finish_summary_run(run_date):
    await query("UPDATE email_summary_run SET finished_at = NOW() WHERE run_date = $1", [run_date])


async def create_summary(recipient_email, summary_date, message_ids):
    """Records one person's summary and attaches its emails. Returns the summary id, or
    None when that person already has a summary for the day."""
    result = await query(
        """INSERT INTO email_summary (recipient_email, summary_date)
           VALUES ($1, $2)
           ON CONFLICT (recipient_email, summary_date) DO NOTHING
           RETURNING id""",
        [recipient_email, summary_date],
    )

    if not result.rows:
        return None

    summary_id = result.rows[0]["id"]
    await query("UPDATE email_message SET summary_id = $1 WHERE id = ANY($2)", [summary_id, message_ids])

    return summary_id


MARK_SUMMARY_SQL = """
UPDATE email_summary
SET status = $2, sent_at = CASE WHEN $2 = 'sent' THEN NOW() END, last_error = $3, attempts = attempts + 1
WHERE id = $1
"""

MARK_SUMMARY_MESSAGES_SQL = """
UPDATE email_message
SET status = $2, sent_at = CASE WHEN $2 = 'sent' THEN NOW() END, last_error = $3
WHERE summary_id = $1
"""


async def mark_summary(summary_id, status, error=None):
    """Sets the summary and every email in it to sent, skipped, or failed."""
    await query(MARK_SUMMARY_SQL, [summary_id, status, error])
    await query(MARK_SUMMARY_MESSAGES_SQL, [summary_id, status, error])
