"""Submitted letter responses are kept: editing one starts a new version, and the packet cannot
go to A&T before the letter is shared."""

import pytest

from app.db import query
from tests.integration import workflow_steps as steps
from tests.integration.factories import create_fet_team, make_cast

pytestmark = pytest.mark.integration

CANDIDATE_VERSIONS_SQL = """
SELECT convert_from(resp.content, 'UTF8') AS content, resp.is_submitted, resp.superseded_at IS NOT NULL AS is_superseded
  FROM doc_review dr
  JOIN response resp ON resp.id = dr.response_id
 WHERE dr.review_id = $1
   AND dr.doc_id IS NULL
   AND resp.created_by_faculty_id = $2
 ORDER BY resp.id
"""


async def candidate_versions(cast, review_id):
    return [dict(row) for row in (await query(CANDIDATE_VERSIONS_SQL, [review_id, cast.candidate])).rows]


async def shared_review():
    cast = await make_cast()
    review_id = await create_fet_team(cast)
    await steps.submit_comprehensive_review(cast, review_id)
    await steps.upload_letter(cast, review_id)
    await steps.agree_and_share_letter(cast, review_id)

    return cast, review_id


def test_editing_a_submitted_response_keeps_the_submitted_version(run):
    async def scenario():
        cast, review_id = await shared_review()
        steps.expect_ok(await steps.respond_to_letter(cast.candidate, "faculty_member", review_id, "First"))
        saved = await steps.save_response_draft(cast.candidate, "faculty_member", review_id, "Second")

        return saved, await candidate_versions(cast, review_id)

    saved, versions = run(scenario)

    assert saved["status"] == 200
    assert saved["json"]["hasSubmitted"] is True
    assert saved["json"]["mine"]["content"] == "Second"
    assert saved["json"]["mine"]["isSubmitted"] is False
    assert versions == [
        {"content": "First", "is_submitted": True, "is_superseded": False},
        {"content": "Second", "is_submitted": False, "is_superseded": False},
    ]


def test_submitting_a_new_version_sets_the_old_one_aside(run):
    async def scenario():
        cast, review_id = await shared_review()
        steps.expect_ok(await steps.respond_to_letter(cast.candidate, "faculty_member", review_id, "First"))
        steps.expect_ok(await steps.save_response_draft(cast.candidate, "faculty_member", review_id, "Second"))
        submitted = await steps.respond_to_letter(cast.candidate, "faculty_member", review_id, "Second")

        return submitted, await candidate_versions(cast, review_id)

    submitted, versions = run(scenario)

    assert submitted["json"]["mine"]["content"] == "Second"
    assert [item["content"] for item in submitted["json"]["previous"]] == ["First"]
    assert submitted["json"]["previous"][0]["isEarlierLetter"] is False
    assert versions == [
        {"content": "First", "is_submitted": True, "is_superseded": True},
        {"content": "Second", "is_submitted": True, "is_superseded": False},
    ]


def test_submitting_the_same_response_again_makes_no_new_version(run):
    async def scenario():
        cast, review_id = await shared_review()
        steps.expect_ok(await steps.respond_to_letter(cast.candidate, "faculty_member", review_id, "First"))
        steps.expect_ok(await steps.respond_to_letter(cast.candidate, "faculty_member", review_id, "First"))

        return await candidate_versions(cast, review_id)

    assert run(scenario) == [{"content": "First", "is_submitted": True, "is_superseded": False}]


def test_the_packet_cannot_go_before_the_letter_is_shared(run):
    async def scenario():
        cast = await make_cast()
        review_id = await create_fet_team(cast)
        await steps.submit_observation(cast, review_id)
        await steps.submit_comprehensive_review(cast, review_id)
        await steps.upload_letter(cast, review_id)
        await steps.agree_to_letter(cast, review_id)

        return await steps.submit_packet(cast, review_id)

    result = run(scenario)

    assert result["status"] == 409
    assert result["json"]["error"].startswith("Share the letter")
