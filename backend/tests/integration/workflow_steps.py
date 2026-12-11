"""One function per step of a tenure review, each calling the real handler as the person who
does that step. Tests chain them to reach a stage, then check the database."""

from app.handlers.fet_forms.comprehensive_review_handlers import (
    handle_post_comprehensive_review_file,
    handle_post_comprehensive_review_submit,
)
from app.handlers.fet_forms.letter_response_handlers import (
    handle_post_letter_response_submit,
    handle_put_letter_response,
)
from app.handlers.fet_forms.observation_handlers import (
    handle_post_observation_file,
    handle_post_observation_submit,
    handle_post_review_observation,
)
from app.handlers.fet_forms.post_form_d_acknowledgment import handle_post_form_d_acknowledgment
from app.handlers.fet_forms.post_packet import handle_post_packet
from app.handlers.fet_forms.recommendation_letter_handlers import (
    handle_post_letter_agreement,
    handle_post_letter_share,
    handle_post_recommendation_letter_file,
)
from app.handlers.table.packet_decision_handlers import (
    handle_patch_at_forward,
    handle_patch_president_decision,
    handle_patch_provost_forward,
)
from tests.integration.factories import (
    call,
    create_fet_team,
    make_cast,
    pdf_upload,
    request,
    sign_in_faculty,
    sign_in_staff,
)


def expect_ok(result):
    assert result["status"] in (200, 201, 204), result

    return result


async def as_faculty(faculty_id, role, review_id):
    return await sign_in_faculty(faculty_id, role, activeReviewId=review_id)


async def team_members(cast):
    return [(cast.lead, "fet_lead"), (cast.member_a, "fet_member"), (cast.member_b, "fet_member")]


async def submit_observation(cast, review_id):
    member = await as_faculty(cast.member_a, "fet_member", review_id)
    created = expect_ok(await call(
        handle_post_review_observation,
        request(member, params={"reviewId": str(review_id)}, body={"formType": "c1"}),
    ))
    params = {"id": str(created["json"]["id"])}
    expect_ok(await call(
        handle_post_observation_file,
        request(member, params=params, body={"formType": "c1"}, file=pdf_upload("observation.pdf")),
    ))
    expect_ok(await call(handle_post_observation_submit, request(member, params=params)))

    return int(params["id"])


async def submit_comprehensive_review(cast, review_id):
    lead = await as_faculty(cast.lead, "fet_lead", review_id)
    params = {"reviewId": str(review_id)}
    expect_ok(await call(
        handle_post_comprehensive_review_file,
        request(lead, params=params, file=pdf_upload("form-d.pdf")),
    ))
    expect_ok(await call(handle_post_comprehensive_review_submit, request(lead, params=params)))

    for faculty_id, role in await team_members(cast):
        person = await as_faculty(faculty_id, role, review_id)
        expect_ok(await call(
            handle_post_form_d_acknowledgment,
            request(person, params=params, body={"status": "agreed"}),
        ))


async def upload_letter(cast, review_id, name="letter.pdf"):
    lead = await as_faculty(cast.lead, "fet_lead", review_id)
    expect_ok(await call(
        handle_post_recommendation_letter_file,
        request(lead, params={"reviewId": str(review_id)}, file=pdf_upload(name)),
    ))


async def agree_to_letter(cast, review_id):
    params = {"reviewId": str(review_id)}

    for faculty_id, role in await team_members(cast):
        person = await as_faculty(faculty_id, role, review_id)
        expect_ok(await call(handle_post_letter_agreement, request(person, params=params, body={"status": "agreed"})))


async def agree_and_share_letter(cast, review_id):
    params = {"reviewId": str(review_id)}
    await agree_to_letter(cast, review_id)
    lead = await as_faculty(cast.lead, "fet_lead", review_id)
    expect_ok(await call(handle_post_letter_share, request(lead, params=params)))


async def respond_to_letter(faculty_id, role, review_id, content="I have read the letter."):
    person = await as_faculty(faculty_id, role, review_id)

    return await call(
        handle_post_letter_response_submit,
        request(person, params={"reviewId": str(review_id)}, body={"content": content}),
    )


async def save_response_draft(faculty_id, role, review_id, content):
    person = await as_faculty(faculty_id, role, review_id)

    return await call(
        handle_put_letter_response,
        request(person, params={"reviewId": str(review_id)}, body={"content": content}),
    )


async def everyone_responds(cast, review_id):
    expect_ok(await respond_to_letter(cast.candidate, "faculty_member", review_id))
    expect_ok(await respond_to_letter(cast.chair, "department_chair", review_id))
    expect_ok(await respond_to_letter(cast.dean, "division_dean", review_id))


async def submit_packet(cast, review_id):
    lead = await as_faculty(cast.lead, "fet_lead", review_id)

    return await call(handle_post_packet, request(lead, params={"reviewId": str(review_id)}))


async def review_ready_for_packet():
    """A cast and a review where every FET step is done and all responses are in."""
    cast = await make_cast()
    review_id = await create_fet_team(cast)
    await submit_observation(cast, review_id)
    await submit_comprehensive_review(cast, review_id)
    await upload_letter(cast, review_id)
    await agree_and_share_letter(cast, review_id)
    await everyone_responds(cast, review_id)

    return cast, review_id


async def staff_decides(handler, staff_id, role, review_id, body=None):
    person = await sign_in_staff(staff_id, role)

    return await call(handler, request(person, params={"reviewId": str(review_id)}, body=body or {}))


async def send_through_approvals(cast, review_id):
    expect_ok(await staff_decides(handle_patch_at_forward, cast.admin, "admin", review_id, {"recommend": True}))
    expect_ok(await staff_decides(handle_patch_provost_forward, cast.provost, "provost", review_id))
    expect_ok(await staff_decides(
        handle_patch_president_decision, cast.president, "president", review_id, {"approved": True},
    ))
