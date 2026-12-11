"""Who may see or do what, checked against real assignments, offices and staff roles."""

import pytest

from app.db import query
from app.errors import HttpError
from app.handlers.dossiers.dossier_handlers import handle_get_dossier
from app.handlers.fet_forms.observation_handlers import handle_post_review_observation
from app.handlers.fet_forms.recommendation_letter_handlers import handle_post_recommendation_letter_file
from app.handlers.fet_teams.fet_team_handlers import handle_patch_fet_team, handle_post_fet_team
from app.handlers.table.packet_decision_handlers import (
    handle_patch_at_forward,
    handle_patch_president_decision,
    handle_patch_provost_decision,
)
from app.lib.auth.identity import identity_from_claims
from tests.integration import workflow_steps as steps
from tests.integration.factories import (
    call,
    create_fet_team,
    make_cast,
    make_office,
    pdf_upload,
    request,
    sign_in_faculty,
    sign_in_staff,
)

pytestmark = pytest.mark.integration


def open_dossiers_as(faculty_id_of, role, owner_of):
    async def scenario():
        cast = await make_cast()
        await create_fet_team(cast)
        viewer_id = faculty_id_of(cast)
        viewer = await sign_in_faculty(viewer_id, role)
        own = await call(handle_get_dossier, request(viewer, params={"facultyId": str(viewer_id)}))
        other = await call(handle_get_dossier, request(viewer, params={"facultyId": str(owner_of(cast))}))

        return own, other

    return scenario


def test_fet_member_cannot_open_a_dossier_outside_their_reviews(run):
    own, other = run(open_dossiers_as(lambda cast: cast.member_a, "fet_member", lambda cast: cast.outsider))

    assert own["status"] == 200, own
    assert other["status"] == 403, other


def test_faculty_member_cannot_open_someone_elses_dossier(run):
    own, other = run(open_dossiers_as(lambda cast: cast.outsider, "faculty_member", lambda cast: cast.candidate))

    assert own["status"] == 200, own
    assert other["status"] == 403, other


def test_chair_opens_dossiers_in_their_department_only(run):
    own, outside = run(open_dossiers_as(lambda cast: cast.chair, "department_chair", lambda cast: cast.outsider))
    _, candidate = run(open_dossiers_as(lambda cast: cast.chair, "department_chair", lambda cast: cast.candidate))

    assert own["status"] == 200, own
    assert candidate["status"] == 200, candidate
    assert outside["status"] == 403, outside


def test_dean_opens_dossiers_in_their_division_only(run):
    _, candidate = run(open_dossiers_as(lambda cast: cast.dean, "division_dean", lambda cast: cast.candidate))
    _, outside = run(open_dossiers_as(lambda cast: cast.dean, "division_dean", lambda cast: cast.outsider))

    assert candidate["status"] == 200, candidate
    assert outside["status"] == 403, outside


def test_only_team_members_can_record_an_observation(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        body = {"formType": "c1"}
        params = {"reviewId": str(review_id)}
        member = await sign_in_faculty(cast.member_a, "fet_member", activeReviewId=review_id)
        outsider = await sign_in_faculty(cast.outsider, "fet_member", activeReviewId=review_id)

        return (
            await call(handle_post_review_observation, request(member, params=params, body=body)),
            await call(handle_post_review_observation, request(outsider, params=params, body=body)),
        )

    member_result, outsider_result = run(scenario)

    assert member_result["status"] == 201, member_result
    assert outsider_result["status"] == 403, outsider_result


def test_only_the_fet_lead_can_upload_the_letter(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        member = await sign_in_faculty(cast.member_a, "fet_member", activeReviewId=review_id)

        return await call(
            handle_post_recommendation_letter_file,
            request(member, params={"reviewId": str(review_id)}, file=pdf_upload()),
        )

    result = run(scenario)

    assert result["status"] == 403
    assert result["json"]["error"] == "Only the FET lead can upload this letter"


def test_member_taken_off_the_team_loses_access(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        admin = await sign_in_staff(cast.admin, "admin")
        body = {
            "reviewId": review_id,
            "facultyId": cast.candidate,
            "leadId": cast.lead,
            "memberIds": [cast.lead, cast.member_a],
            "dueDate": "2027-03-01",
            "reviewType": "tenure",
        }
        edited = await call(handle_patch_fet_team, request(admin, params={"reviewId": str(review_id)}, body=body))
        removed = await sign_in_faculty(cast.member_b, "fet_member", activeReviewId=review_id)
        attempt = await call(
            handle_post_review_observation,
            request(removed, params={"reviewId": str(review_id)}, body={"formType": "c1"}),
        )

        return edited, attempt

    edited, attempt = run(scenario)

    assert edited["status"] == 200, edited
    assert attempt["status"] == 403, attempt


def test_dean_cannot_build_a_team_outside_their_division(run):
    async def scenario():
        cast = await make_cast()
        await make_office(cast.outsider, "division_dean", division="Humanities")
        dean = await sign_in_faculty(cast.outsider, "division_dean")
        body = {
            "facultyId": cast.candidate,
            "leadId": cast.lead,
            "memberIds": [cast.lead, cast.member_a, cast.member_b],
            "dueDate": "2027-03-01",
            "reviewType": "tenure",
        }

        return await call(handle_post_fet_team, request(dean, body=body))

    result = run(scenario)

    assert result["status"] == 403
    assert result["json"]["error"] == "That faculty member is outside your division"


def test_chair_from_another_department_cannot_respond_to_the_letter(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await make_office(cast.outsider, "department_chair", department="History", division="Humanities")
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_and_share_letter(cast, review_id)

        return await steps.respond_to_letter(cast.outsider, "department_chair", review_id)

    result = run(scenario)

    assert result["status"] == 403, result


@pytest.mark.parametrize(
    ("handler", "staff_field", "role", "body"),
    [
        (handle_patch_at_forward, "atc", "atc", {}),
        (handle_patch_provost_decision, "admin", "admin", {}),
        (handle_patch_president_decision, "provost", "provost", {"approved": True}),
    ],
    ids=["atc-cannot-send-to-provost", "admin-cannot-decide-for-provost", "provost-cannot-decide-for-president"],
)
def test_each_packet_decision_belongs_to_one_staff_role(run, handler, staff_field, role, body):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)

        return await steps.staff_decides(handler, getattr(cast, staff_field), role, review_id, body)

    result = run(scenario)

    assert result["status"] == 403, result


def test_admin_acting_as_a_faculty_member_loses_admin_powers(run):
    async def scenario():
        cast = await make_cast()
        admin = await sign_in_staff(cast.admin, "faculty_member", activeFacultyId=cast.outsider)
        body = {
            "facultyId": cast.candidate,
            "leadId": cast.lead,
            "memberIds": [cast.lead, cast.member_a, cast.member_b],
            "dueDate": "2027-03-01",
            "reviewType": "tenure",
        }

        return await call(handle_post_fet_team, request(admin, body=body))

    result = run(scenario)

    assert result["status"] == 403, result


def test_people_without_an_account_or_with_a_revoked_role_are_turned_away(run):
    async def scenario():
        cast = await make_cast()
        await query("UPDATE staff_role SET revoked_at = NOW() WHERE staff_id = $1", [cast.atc])
        revoked_email = (await query("SELECT email FROM staff WHERE id = $1", [cast.atc])).rows[0]["email"]
        outcomes = []

        for email in ("nobody@test.example", revoked_email):
            try:
                await identity_from_claims({"email": email})
                outcomes.append(None)
            except HttpError as error:
                outcomes.append(error.status_code)

        return outcomes

    assert run(scenario) == [403, 403]
