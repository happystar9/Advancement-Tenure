"""Background jobs against the real tables: the Banner pull (fed plain rows, never Oracle)
and the email queue (sending is faked; nothing leaves the test)."""

from datetime import date

import pytest

from app.db import query
from app.handlers.table.get_reviews import handle_get_reviews
from app.lib.banner import banner_sync
from app.lib.email import email_worker
from tests.integration import workflow_steps as steps
from tests.integration.factories import (
    DEPARTMENT,
    DIVISION,
    call,
    create_fet_team,
    make_cast,
    make_faculty,
    request,
    sign_in_staff,
)

pytestmark = pytest.mark.integration

# Not a real Banner code, so it never clashes with the department_division reference rows.
TEST_DEPARTMENT_CODE = "ZTEST"


def banner_row(banner_id, first_name, last_name, email, rank):
    return {
        "BANNER_ID": banner_id,
        "FIRST_NAME": first_name,
        "LAST_NAME": last_name,
        "COLLEGE_EMAIL": email,
        "DEPARTMENT_CODE": TEST_DEPARTMENT_CODE,
        "DEPARTMENT": DEPARTMENT,
        "RANK": rank,
        "TENURE_STATUS": "Tenured",
        "FIRST_HIRE_DATE": date(2020, 8, 15),
        "RANK_START_DATE": date(2020, 8, 15),
    }


def fake_banner(monkeypatch, faculty_rows, course_rows=None, failure=None):
    async def faculty():
        return faculty_rows

    async def courses():
        if failure:
            raise failure

        return course_rows or []

    async def terms():
        return []

    monkeypatch.setattr(banner_sync, "fetch_banner_faculty", faculty)
    monkeypatch.setattr(banner_sync, "fetch_banner_courses", courses)
    monkeypatch.setattr(banner_sync, "fetch_banner_terms", terms)


async def existing_person_in_banner():
    await query("INSERT INTO department_division (department_code, division) VALUES ($1, $2)", [TEST_DEPARTMENT_CODE, DIVISION])
    faculty_id = await make_faculty("Robin", "Rank")
    person = (await query("SELECT banner_id, email FROM faculty WHERE id = $1", [faculty_id])).rows[0]

    return faculty_id, person


def test_banner_pull_flags_differences_without_changing_faculty(run, monkeypatch):
    async def scenario():
        faculty_id, person = await existing_person_in_banner()
        course = {"BANNER_ID": person["banner_id"], "TERM_CODE": "202640", "CRN": "40001", "SUBJECT_CODE": "BIOL"}
        fake_banner(monkeypatch, [
            banner_row(person["banner_id"], "Robin", "Rank", person["email"], "Professor"),
            banner_row("NEW00001", "Newly", "Hired", "newly.hired@test.example", "Assistant Professor"),
        ], course_rows=[course])
        result = await banner_sync.pull_banner(banner_sync.MANUAL)
        conflicts = await query(
            "SELECT kind, field, faculty_id FROM banner_conflict WHERE status = 'open' ORDER BY kind", [],
        )
        rank = await query("SELECT rank FROM faculty WHERE id = $1", [faculty_id])
        courses = await query("SELECT crn FROM banner_course WHERE banner_id = $1", [person["banner_id"]])
        runs = await query("SELECT status FROM banner_sync_run", [])

        return faculty_id, result, conflicts.rows, rank.rows[0]["rank"], courses.rows, runs.rows

    faculty_id, result, conflicts, rank, courses, runs = run(scenario)

    assert result["pulled"] == 2
    assert conflicts == [
        {"kind": "field", "field": "rank", "faculty_id": faculty_id},
        {"kind": "new_person", "field": "", "faculty_id": None},
    ]
    assert rank == "Associate Professor"
    assert courses == [{"crn": "40001"}]
    assert runs == [{"status": "succeeded"}]


def test_failed_banner_pull_saves_nothing_and_records_the_failure(run, monkeypatch):
    async def scenario():
        _faculty_id, person = await existing_person_in_banner()
        fake_banner(
            monkeypatch,
            [banner_row(person["banner_id"], "Robin", "Rank", person["email"], "Professor")],
            failure=RuntimeError("Banner went away"),
        )

        with pytest.raises(RuntimeError):
            await banner_sync.pull_banner(banner_sync.MANUAL)

        conflicts = await query("SELECT COUNT(*) AS count FROM banner_conflict", [])
        runs = await query("SELECT status, message FROM banner_sync_run", [])

        return conflicts.rows[0]["count"], runs.rows

    conflict_count, runs = run(scenario)

    assert conflict_count == 0
    assert len(runs) == 1
    assert runs[0]["status"] == "failed"


async def shared_letter_emails():
    cast = await make_cast()
    review_id = await create_fet_team(cast)
    await steps.submit_comprehensive_review(cast, review_id)
    await steps.upload_letter(cast, review_id)
    await steps.agree_and_share_letter(cast, review_id)
    recipients = await query(
        """SELECT email FROM faculty WHERE id = ANY($1::int[])""",
        [[cast.candidate, cast.chair, cast.dean]],
    )

    return review_id, {row["email"] for row in recipients.rows}


async def queued_for(review_id, emails):
    result = await query(
        "SELECT recipient_email, status FROM email_message WHERE review_id = $1 AND recipient_email = ANY($2::text[])",
        [review_id, sorted(emails)],
    )

    return result.rows


def test_sharing_the_letter_queues_email_and_the_worker_skips_it_while_sending_is_off(run, monkeypatch):
    monkeypatch.setenv("EMAIL_SENDING_ENABLED", "false")

    async def scenario():
        review_id, emails = await shared_letter_emails()
        queued = await queued_for(review_id, emails)
        await email_worker.run_email_cycle()

        return emails, queued, await queued_for(review_id, emails)

    emails, queued, after = run(scenario)

    assert {row["recipient_email"] for row in queued} == emails
    assert {row["status"] for row in queued} == {"pending"}
    assert {row["status"] for row in after} == {"skipped"}


def test_email_worker_sends_pending_notifications_when_sending_is_on(run, monkeypatch):
    sent_to = []

    async def fake_send(_config, recipient, _subject, _text, _html):
        sent_to.append(recipient)

    monkeypatch.setenv("EMAIL_SENDING_ENABLED", "true")
    monkeypatch.setenv("SMTP_HOST", "smtp.test.invalid")
    monkeypatch.setenv("SMTP_PORT", "1025")
    monkeypatch.setattr(email_worker, "send_email", fake_send)

    async def scenario():
        review_id, emails = await shared_letter_emails()
        await email_worker.run_email_cycle()

        return emails, await queued_for(review_id, emails)

    emails, after = run(scenario)

    assert emails <= set(sent_to)
    assert {row["status"] for row in after} == {"sent"}


def test_admin_review_table_lists_the_open_review(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        admin = await sign_in_staff(cast.admin, "admin")

        return review_id, await call(handle_get_reviews, request(admin, query_args={}))

    review_id, result = run(scenario)

    assert result["status"] == 200, result
    assert str(review_id) in str(result["json"])
