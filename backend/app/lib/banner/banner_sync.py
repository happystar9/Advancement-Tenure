"""One Banner pull, shared by the admin button and the nightly schedule. A pull never
changes faculty data: differences become conflicts for an admin to review (see
banner_staging). Only one pull runs at a time across every backend instance.

Decides what a Banner pull flags for review. Nothing here writes to the database:
the plan lists the last Banner value of every field and the conflicts to open.

When the nightly Banner pull runs. One attempt per day, never retried: if Banner is
down, the next try is tomorrow, or an admin pulls by hand.

Runs the Banner pull once a day (see banner_sync_schedule) inside the backend
process, the same pull as the admin button. A failed pull is not retried until the
next day. Skips quietly when Banner is not set up."""

import asyncio
import logging
from datetime import datetime, timedelta, timezone

from app.db import try_advisory_lock, with_transaction
from app.errors import HttpError
from app.lib.audit.record_audit import record_system_audit
from app.lib.banner.banner_course import academic_terms_from_rows, course_rows
from app.lib.banner.banner_person import people_to_sync, pulled_banner_ids
from app.lib.school_zone import SCHOOL_ZONE
from app.repositories.academic_terms import save_academic_terms
from app.repositories.banner.banner_course_repository import replace_banner_courses
from app.repositories.banner.banner_source import (
    fetch_banner_courses,
    fetch_banner_faculty,
    fetch_banner_terms,
    is_banner_configured,
)
from app.repositories.banner.banner_staging import (
    find_department_divisions,
    stage_people,
)
from app.repositories.banner.banner_sync_run_repository import (
    find_last_scheduled_attempt,
    finish_sync_run,
    start_sync_run,
)

MANUAL = "manual"
SCHEDULED = "scheduled"

# Any constant works, as long as nothing else in the app takes the same advisory lock.
BANNER_SYNC_LOCK_KEY = 4_206_001


def banner_sync_lock():
    return try_advisory_lock(BANNER_SYNC_LOCK_KEY)


def sync_summary(result):
    courses = (
        "course sections kept, Banner returned none" if result["isCoursesKept"]
        else f"{result['coursesSaved']} course sections"
    )

    return (
        f"Banner pull: {result['pulled']} pulled, {result['newConflicts']} new conflicts, "
        f"{result['openConflicts']} open, {result.get('departed', 0)} no longer in Banner, "
        f"{result['skippedTotal']} skipped, "
        f"{result['termsSaved']} semesters, {courses}"
    )


# Conflicts, semesters and courses from one pull save together or not at all.
async def _apply_pull(rows, course_banner_rows, term_rows):
    people, skipped = people_to_sync(rows, await find_department_divisions())

    # Banner owns courses, so a pull replaces them. An empty answer is more likely a
    # Banner problem than a real empty college, so stored courses are kept, not wiped.
    is_courses_kept = not people or not course_banner_rows

    async def save(client):
        staged = await stage_people(client, people, pulled_banner_ids(rows))
        terms_saved = await save_academic_terms(client, academic_terms_from_rows(term_rows))
        courses_saved = 0 if is_courses_kept else await replace_banner_courses(
            client,
            course_rows(course_banner_rows, {person["banner_id"] for person in people}),
        )

        return staged, terms_saved, courses_saved

    staged, terms_saved, courses_saved = await with_transaction(save)

    return {
        "pulled": len(rows),
        **staged,
        "termsSaved": terms_saved,
        "coursesSaved": courses_saved,
        "isCoursesKept": is_courses_kept,
        "skippedTotal": sum(skipped.values()),
        "skipped": skipped,
        "noSchoolDepartments": sorted({
            f"{person['department']} ({person['department_code']})" for person in people
            if person["department_code"] and not person["division"]
        }),
    }


# Everything is read from Banner before anything is saved, so a Banner failure changes nothing.
async def _pull(outcome):
    rows = await fetch_banner_faculty()
    course_banner_rows = await fetch_banner_courses()
    term_rows = await fetch_banner_terms()
    outcome.update(faculty_pulled=len(rows), courses_pulled=len(course_banner_rows))

    return await _apply_pull(rows, course_banner_rows, term_rows)


async def pull_banner(trigger):
    """Runs a pull and records it. The caller must hold banner_sync_lock(). The run is
    recorded before Banner is queried: if that write fails, Banner is never touched.
    """
    run_id = await start_sync_run(trigger)
    outcome = {}

    try:
        result = await _pull(outcome)
    except Exception as error:
        await _record_failed_run(run_id, outcome, error)
        raise

    await finish_sync_run(run_id, {**outcome, "status": "succeeded"})

    return result


def failed_run_message(error):
    """Our own error messages are safe to keep; anything else is summed up and left to the log."""
    if isinstance(error, HttpError):
        return str(error)

    return PULL_FAILED


async def _record_failed_run(run_id, outcome, error):
    """Records the failure without letting a second error hide the first one."""
    try:
        await finish_sync_run(run_id, {**outcome, "status": "failed", "message": failed_run_message(error)})
    except Exception:
        logger.exception("Could not record failed Banner pull %s", run_id)


SYNC_ZONE = SCHOOL_ZONE
SYNC_HOUR = 5


def latest_slot(now):
    """The most recent scheduled pull time at or before `now`."""
    local = now.astimezone(SYNC_ZONE)
    slot = local.replace(hour=SYNC_HOUR, minute=0, second=0, microsecond=0)

    if slot > local:
        slot -= timedelta(days=1)

    return slot


def is_scheduled_run_due(now, last_attempt_at):
    return last_attempt_at is None or last_attempt_at < latest_slot(now)


logger = logging.getLogger("app")

PULL_FAILED = "The Banner pull failed. See the server log for details"

CHECK_EVERY_SECONDS = 300
SYSTEM_ACTOR = "Scheduled Banner sync"


async def _is_due(now):
    return is_scheduled_run_due(now, await find_last_scheduled_attempt())


async def run_scheduled_banner_sync(now=None):
    """Pulls when today's run is due. Returns the result, or None when nothing ran.
    Due is checked again under the lock so two backend instances never both pull.
    """
    now = now or datetime.now(timezone.utc)

    if not is_banner_configured() or not await _is_due(now):
        return None

    async with banner_sync_lock() as is_locked:
        if not is_locked or not await _is_due(now):
            return None

        result = await pull_banner(SCHEDULED)

    await record_system_audit(SYSTEM_ACTOR, {
        "action": "sync",
        "tableName": "faculty",
        "summary": sync_summary(result),
        "details": result,
    })

    return result


async def banner_sync_worker():
    while True:
        try:
            await run_scheduled_banner_sync()
        except Exception:
            logger.exception("Scheduled Banner pull failed, next try is tomorrow")

        await asyncio.sleep(CHECK_EVERY_SECONDS)
