from app.lib.fet_forms.response_versions import (
    current_versions,
    has_submitted_version,
    is_earlier_letter_response,
    is_unchanged_resubmit,
)

SUBMITTED = {"id": 4, "created_by_faculty_id": 9, "is_submitted": True, "content": "First"}
DRAFT = {"id": 5, "created_by_faculty_id": 9, "is_submitted": False, "content": "Second"}
OTHER_DRAFT = {"id": 6, "created_by_faculty_id": 12, "is_submitted": False}


def test_a_submitted_version_stands_in_for_its_newer_draft():
    assert current_versions([DRAFT, SUBMITTED, OTHER_DRAFT]) == [SUBMITTED, OTHER_DRAFT]


def test_a_first_draft_is_still_listed():
    assert current_versions([DRAFT]) == [DRAFT]


def test_a_draft_over_a_submitted_version_still_counts_as_submitted():
    assert has_submitted_version([DRAFT, SUBMITTED], 9) is True
    assert has_submitted_version([DRAFT], 9) is False
    assert has_submitted_version([SUBMITTED], 12) is False


def test_responses_superseded_by_a_letter_revision_answered_the_earlier_letter():
    revised = "2026-11-10T18:00:00Z"

    assert is_earlier_letter_response("2026-11-10T18:00:00Z", revised) is True
    assert is_earlier_letter_response("2026-11-01T18:00:00Z", revised) is True
    assert is_earlier_letter_response("2026-11-12T18:00:00Z", revised) is False
    assert is_earlier_letter_response("2026-11-12T18:00:00Z", None) is False


def test_submitting_the_same_text_again_makes_no_new_version():
    assert is_unchanged_resubmit(None, SUBMITTED, "First") is True
    assert is_unchanged_resubmit(None, SUBMITTED, "Changed") is False
    assert is_unchanged_resubmit(DRAFT, SUBMITTED, "First") is False
    assert is_unchanged_resubmit(None, None, "First") is False
