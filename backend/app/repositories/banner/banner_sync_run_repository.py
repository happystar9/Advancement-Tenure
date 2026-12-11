from app.db import query

START_RUN_SQL = """
INSERT INTO banner_sync_run (trigger, status)
VALUES ($1, 'running')
RETURNING id
"""

FINISH_RUN_SQL = """
UPDATE banner_sync_run
SET status = $2, finished_at = NOW(), faculty_pulled = $3, courses_pulled = $4, message = $5
WHERE id = $1
"""

LAST_SCHEDULED_SQL = """
SELECT MAX(started_at) AS last_attempt_at
FROM banner_sync_run
WHERE trigger = 'scheduled'
"""


async def start_sync_run(trigger):
    return (await query(START_RUN_SQL, [trigger])).rows[0]["id"]


async def finish_sync_run(run_id, outcome):
    await query(FINISH_RUN_SQL, [
        run_id,
        outcome["status"],
        outcome.get("faculty_pulled"),
        outcome.get("courses_pulled"),
        outcome.get("message"),
    ])


async def find_last_scheduled_attempt():
    """When the schedule last started a pull, however it ended."""
    return (await query(LAST_SCHEDULED_SQL)).rows[0]["last_attempt_at"]
