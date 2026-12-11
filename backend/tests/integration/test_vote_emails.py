"""Agree and disagree marks queue their emails in the same transaction as the mark."""

import pytest

from app.db import query
from app.handlers.fet_forms.recommendation_letter_handlers import handle_post_letter_agreement
from app.lib.email import review_notifications
from tests.integration import workflow_steps as steps
from tests.integration.factories import call, create_fet_team, make_cast, request

pytestmark = pytest.mark.integration


async def lead_emails(review_id, lead_id):
    result = await query(
        """SELECT m.email_code
           FROM email_message m
           JOIN faculty f ON LOWER(f.email) = m.recipient_email
           WHERE m.review_id = $1 AND f.id = $2
           ORDER BY m.id""",
        [review_id, lead_id],
    )

    return [row["email_code"] for row in result.rows]


def test_letter_marks_queue_the_disagreement_and_team_ready_emails_for_the_lead(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        before = await lead_emails(review_id, cast.lead)
        params = {"reviewId": str(review_id)}
        marks = [(cast.member_a, "fet_member", "disagreed"), (cast.member_b, "fet_member", "agreed"), (cast.lead, "fet_lead", "agreed")]

        for faculty_id, role, status in marks:
            person = await steps.as_faculty(faculty_id, role, review_id)
            steps.expect_ok(await call(handle_post_letter_agreement, request(person, params=params, body={"status": status})))

        return before, await lead_emails(review_id, cast.lead)

    before, after = run(scenario)

    assert "L2" not in before
    assert after[len(before):] == ["L3", "L2"]


def test_a_failing_email_query_still_saves_the_mark(run, monkeypatch):
    async def broken_lookup(_review_id, client):
        await client.query("SELECT * FROM table_that_does_not_exist")

    monkeypatch.setattr(review_notifications, "load_review_context", broken_lookup)

    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        person = await steps.as_faculty(cast.member_a, "fet_member", review_id)
        result = await call(handle_post_letter_agreement, request(person, params={"reviewId": str(review_id)}, body={"status": "agreed"}))
        mark = await query(
            "SELECT lor_approval_status FROM fac_review WHERE review_id = $1 AND fac_id = $2",
            [review_id, cast.member_a],
        )

        return result["status"], mark.rows[0]["lor_approval_status"]

    assert run(scenario) == (200, True)
