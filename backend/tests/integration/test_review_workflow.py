"""Walks one tenure review through every stage with the real handlers and checks what each
stage leaves in the database."""

import pytest

from app.db import query
from app.handlers.dossiers.dossier_doc_handlers import handle_post_dossier_doc
from app.handlers.dossiers.dossier_handlers import handle_get_dossier
from app.handlers.fet_forms.letter_dissent_handlers import handle_post_letter_dissent
from app.handlers.fet_forms.recommendation_letter_handlers import (
    handle_post_letter_agreement,
    handle_post_letter_share,
)
from tests.integration import workflow_steps as steps
from tests.integration.factories import (
    call,
    create_fet_team,
    make_cast,
    pdf_upload,
    request,
    sign_in_faculty,
)

pytestmark = pytest.mark.integration


async def review_row(review_id):
    return (await query("SELECT * FROM review WHERE id = $1", [review_id])).rows[0]


async def rows(sql, params):
    return (await query(sql, params)).rows


async def team_on_review(review_id):
    return await rows(
        """SELECT fr.fac_id, r.name AS role_name, fr.form_d_ack_status, fr.lor_approval_status
           FROM fac_review fr JOIN role r ON r.id = fr.role_id
           WHERE fr.review_id = $1 ORDER BY fr.fac_id""",
        [review_id],
    )


def test_admin_creating_a_team_opens_a_review_on_the_candidates_dossier(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        review = await rows(
            """SELECT rt.type, d.faculty_id FROM review rv
               JOIN review_type rt ON rt.id = rv.type_id
               JOIN dossier d ON d.id = rv.dossier_id
               WHERE rv.id = $1""",
            [review_id],
        )
        audit = await rows("SELECT action FROM audit_logs WHERE table_name = 'review' AND row_id = $1", [review_id])

        return cast, review, await team_on_review(review_id), audit

    cast, review, team, audit = run(scenario)

    assert review == [{"type": "tenure", "faculty_id": cast.candidate}]
    assert {(row["fac_id"], row["role_name"]) for row in team} == {
        (cast.candidate, "faculty_member"),
        (cast.lead, "fet_lead"),
        (cast.member_a, "fet_member"),
        (cast.member_b, "fet_member"),
    }
    assert audit == [{"action": "add"}]


def test_candidate_upload_lands_in_their_dossier_and_sharepoint(run, sharepoint):
    async def scenario():
        cast = await make_cast()
        candidate = await sign_in_faculty(cast.candidate, "faculty_member")
        category = await rows("SELECT id FROM dossier_category WHERE label = 'Cover letter'", [])
        params = {"facultyId": str(cast.candidate)}
        uploaded = await call(
            handle_post_dossier_doc,
            request(candidate, params=params, body={"categoryId": str(category[0]["id"])}, file=pdf_upload("cover.pdf")),
        )
        dossier = await call(handle_get_dossier, request(candidate, params=params))
        docs = await rows(
            """SELECT doc.name, doc.file_path FROM dossier_doc dd
               JOIN dossier d ON d.id = dd.dossier_id JOIN doc ON doc.id = dd.doc_id
               WHERE d.faculty_id = $1""",
            [cast.candidate],
        )

        return uploaded, dossier, docs

    uploaded, dossier, docs = run(scenario)

    assert uploaded["status"] == 201, uploaded
    assert dossier["status"] == 200, dossier
    assert len(docs) == 1
    assert docs[0]["file_path"] in sharepoint.files
    assert docs[0]["name"] in str(dossier["json"])


def test_submitted_observation_is_saved_with_its_file(run, sharepoint):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        observation_id = await steps.submit_observation(cast, review_id)

        return await rows(
            """SELECT co.status, co.source, doc.file_path FROM course_observation co
               JOIN doc ON doc.id = co.doc_id WHERE co.id = $1""",
            [observation_id],
        )

    observation = run(scenario)

    assert observation[0]["status"] == "submitted"
    assert observation[0]["source"] == "file"
    assert observation[0]["file_path"] in sharepoint.files


def test_comprehensive_review_is_submitted_and_every_member_agrees(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        status = await rows("SELECT status FROM comprehensive_review WHERE review_id = $1", [review_id])

        return status, await team_on_review(review_id)

    status, team = run(scenario)

    assert status == [{"status": "submitted"}]
    assert [row["form_d_ack_status"] for row in team if row["role_name"] != "faculty_member"] == [True, True, True]


def test_sharing_the_letter_sends_it_to_candidate_chair_and_dean(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_and_share_letter(cast, review_id)

        return await review_row(review_id)

    review = run(scenario)

    assert review["lor_sent_at"] is not None
    assert (review["lor_sent_candidate"], review["lor_sent_chair"], review["lor_sent_dean"]) == (True, True, True)


def test_letter_cannot_be_sent_before_the_comprehensive_review_is_submitted(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        params = {"reviewId": str(review_id)}
        await steps.upload_letter(cast, review_id)

        for faculty_id, role in await steps.team_members(cast):
            person = await steps.as_faculty(faculty_id, role, review_id)
            await call(handle_post_letter_agreement, request(person, params=params, body={"status": "agreed"}))

        lead = await steps.as_faculty(cast.lead, "fet_lead", review_id)
        result = await call(handle_post_letter_share, request(lead, params=params))

        return result, await review_row(review_id)

    result, review = run(scenario)

    assert result["status"] == 409
    assert result["json"]["error"] == "Submit the comprehensive review before the letter can be sent"
    assert review["lor_sent_at"] is None


def test_candidate_chair_and_dean_responses_are_recorded(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_and_share_letter(cast, review_id)
        await steps.everyone_responds(cast, review_id)
        responses = await rows(
            """SELECT resp.created_by_faculty_id FROM doc_review dr
               JOIN response resp ON resp.id = dr.response_id
               WHERE dr.review_id = $1 AND resp.is_submitted AND resp.superseded_at IS NULL""",
            [review_id],
        )

        return cast, sorted(row["created_by_faculty_id"] for row in responses)

    cast, authors = run(scenario)

    assert authors == sorted([cast.candidate, cast.chair, cast.dean])


def test_replacing_a_shared_letter_sets_earlier_responses_aside(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_and_share_letter(cast, review_id)
        await steps.everyone_responds(cast, review_id)
        await steps.upload_letter(cast, review_id, name="letter-revised.pdf")
        live = await rows(
            """SELECT COUNT(*) AS count FROM doc_review dr JOIN response resp ON resp.id = dr.response_id
               WHERE dr.review_id = $1 AND resp.superseded_at IS NULL""",
            [review_id],
        )

        return await review_row(review_id), live[0]["count"]

    review, live_responses = run(scenario)

    assert review["lor_revised_at"] is not None
    assert live_responses == 0


def test_packet_waits_for_responses_before_it_can_go_to_at(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_observation(cast, review_id)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_and_share_letter(cast, review_id)
        early = await steps.submit_packet(cast, review_id)
        await steps.everyone_responds(cast, review_id)
        on_time = await steps.submit_packet(cast, review_id)

        return early, on_time, await review_row(review_id)

    early, on_time, review = run(scenario)

    assert early["status"] == 409
    assert "Wait for responses" in early["json"]["error"]
    assert on_time["status"] == 200, on_time
    assert review["fet_forward"] is True


def test_full_review_reaches_the_president(run):
    async def scenario():
        cast, review_id = await steps.review_ready_for_packet()
        steps.expect_ok(await steps.submit_packet(cast, review_id))
        await steps.send_through_approvals(cast, review_id)

        return await review_row(review_id)

    review = run(scenario)

    assert review["fet_forward"] is True
    assert review["at_recommend"] is True
    assert review["at_forward"] is True
    assert review["provost_forward"] is True
    assert review["pres_approve"] is True


def test_fet_member_can_add_a_letter_of_dissent(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        member = await sign_in_faculty(cast.member_b, "fet_member", activeReviewId=review_id)
        params = {"reviewId": str(review_id)}
        before_letter = await call(handle_post_letter_dissent, request(member, params=params, file=pdf_upload("dissent.pdf")))
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        after_letter = await call(handle_post_letter_dissent, request(member, params=params, file=pdf_upload("dissent.pdf")))
        dissent = await rows(
            """SELECT doc.created_by_faculty_id FROM doc_review dr JOIN doc ON doc.id = dr.doc_id
               JOIN dossier_category c ON c.id = doc.category_id
               WHERE dr.review_id = $1 AND c.label = 'FET letter of dissent'""",
            [review_id],
        )

        return cast, before_letter, after_letter, dissent

    cast, before_letter, after_letter, dissent = run(scenario)

    assert before_letter["status"] == 409
    assert after_letter["status"] in (200, 201), after_letter
    assert dissent == [{"created_by_faculty_id": cast.member_b}]
