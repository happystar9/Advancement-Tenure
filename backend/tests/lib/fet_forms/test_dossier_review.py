import pytest

from app.errors import HttpError
from app.lib.fet_forms.dossier_review import (
    all_members_reviewed,
    parse_prepare_step,
    to_dossier_review_mark,
    to_dossier_review_payload,
)


def test_parse_prepare_step_accepts_known_steps():
    assert parse_prepare_step("observations") == "observations"
    assert parse_prepare_step("comprehensive") == "comprehensive"


def test_parse_prepare_step_rejects_unknown_values():
    with pytest.raises(HttpError) as exc_info:
        parse_prepare_step("reviewed")

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "step must be observations or comprehensive"


def test_to_dossier_review_mark_maps_both_prepare_timestamps():
    mark = to_dossier_review_mark(
        {
            "faculty_id": 32,
            "name": "Isaac Hatch (past)",
            "role_name": "fet_member",
            "dossier_reviewed_at": "2026-09-29T18:00:00.000Z",
            "comprehensive_prepared_at": "2026-10-01T18:00:00.000Z",
        }
    )

    assert mark == {
        "facultyId": "32",
        "name": "Isaac Hatch (past)",
        "role": "Member",
        "hasReviewedDossier": True,
        "reviewedAt": "2026-09-29T18:00:00.000Z",
        "hasPreparedComprehensive": True,
        "comprehensivePreparedAt": "2026-10-01T18:00:00.000Z",
    }


def test_to_dossier_review_mark_maps_unprepared_rows():
    mark = to_dossier_review_mark(
        {
            "faculty_id": 6,
            "name": "Eliza Peay",
            "role_name": "fet_lead",
            "dossier_reviewed_at": None,
            "comprehensive_prepared_at": None,
        }
    )

    assert mark["hasReviewedDossier"] is False
    assert mark["reviewedAt"] is None
    assert mark["hasPreparedComprehensive"] is False
    assert mark["comprehensivePreparedAt"] is None
    assert mark["role"] == "Lead"


def test_dossier_review_payload_requires_every_member():
    payload = to_dossier_review_payload(
        [
            {
                "faculty_id": 6,
                "name": "Eliza Peay",
                "role_name": "fet_lead",
                "dossier_reviewed_at": "2026-09-29T18:00:00.000Z",
            },
            {
                "faculty_id": 32,
                "name": "Isaac Hatch (past)",
                "role_name": "fet_member",
                "dossier_reviewed_at": None,
            },
        ]
    )

    assert payload["allMembersReviewed"] is False
    assert len(payload["marks"]) == 2
    assert all_members_reviewed(payload["marks"]) is False


def test_dossier_review_payload_all_reviewed():
    payload = to_dossier_review_payload(
        [
            {
                "faculty_id": 6,
                "name": "Eliza Peay",
                "role_name": "fet_lead",
                "dossier_reviewed_at": "2026-09-29T18:00:00.000Z",
            },
            {
                "faculty_id": 32,
                "name": "Isaac Hatch (past)",
                "role_name": "fet_member",
                "dossier_reviewed_at": "2026-09-29T19:00:00.000Z",
            },
        ]
    )

    assert payload["allMembersReviewed"] is True
