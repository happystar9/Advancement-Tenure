import re

import pytest

from app.errors import HttpError
from app.lib.fet_forms.form_d import (
    FORM_D_ALL_ACKED_SQL,
    all_members_acknowledged,
    comprehensive_share_error,
    parse_ack_status,
    stored_ack_status,
    to_acknowledgment_dto,
    to_additional_review_dto,
    to_comprehensive_payload,
)


def test_parse_ack_status_accepts_agreed_disagreed_and_pending():
    assert parse_ack_status("Agreed") == "agreed"
    assert parse_ack_status("acknowledged") == "agreed"
    assert parse_ack_status("Disagreed") == "disagreed"
    assert parse_ack_status("pending") == "pending"


def test_parse_ack_status_rejects_unknown_stances():
    with pytest.raises(HttpError) as exc_info:
        parse_ack_status("maybe")

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "Invalid acknowledgment status"


def test_stored_ack_status_stores_agreed_true_disagreed_false():
    assert stored_ack_status("pending") is None
    assert stored_ack_status("agreed") is True
    assert stored_ack_status("acknowledged") is True
    assert stored_ack_status("disagreed") is False


def test_form_d_acknowledgment_payload_maps_fet_roster_rows():
    acknowledgments = [
        to_acknowledgment_dto(
            {
                "faculty_id": 6,
                "name": "Robert Grant",
                "role_name": "fet_lead",
                "form_d_ack_status": True,
                "form_d_ack_at": "2026-09-21T16:00:00.000Z",
            }
        ),
        to_acknowledgment_dto(
            {
                "faculty_id": 10,
                "name": "James Wheeler",
                "role_name": "fet_member",
                "form_d_ack_status": None,
                "form_d_ack_at": None,
            }
        ),
    ]

    assert acknowledgments[0] == {
        "facultyId": "6",
        "name": "Robert Grant",
        "role": "Lead",
        "status": "agreed",
        "decidedAt": "2026-09-21T16:00:00.000Z",
        "isAccessEnded": False,
    }
    assert acknowledgments[1]["status"] == "pending"
    assert (
        to_acknowledgment_dto(
            {
                "faculty_id": 4,
                "name": "Thomas Barnes",
                "role_name": "fet_member",
                "form_d_ack_status": False,
                "form_d_ack_at": "2026-09-21T16:05:00.000Z",
            }
        )["status"]
        == "disagreed"
    )
    assert all_members_acknowledged(acknowledgments) is False
    assert all_members_acknowledged(
        [{"status": "agreed"}, {"status": "disagreed"}]
    ) is True
    assert all_members_acknowledged([]) is False


def test_comprehensive_payload_attaches_acknowledgments():
    payload = to_comprehensive_payload(
        {
            "id": 3,
            "review_id": 5,
            "source": "form",
            "status": "submitted",
            "payload": {"header": {}},
            "doc_id": None,
            "updated_at": "2026-09-18T18:00:00.000Z",
            "submitted_at": "2026-09-17T17:00:00.000Z",
        },
        [],
    )

    assert payload["record"]["status"] == "submitted"
    assert payload["record"]["submittedAt"] == "2026-09-17T17:00:00.000Z"
    assert payload["acknowledgments"] == []
    assert payload["allMembersAcknowledged"] is False
    assert payload["additionalReviews"] == []
    assert re.search(r"fac_review", FORM_D_ALL_ACKED_SQL)
    assert re.search(r"form_d_ack_status", FORM_D_ALL_ACKED_SQL)


def test_comprehensive_payload_keeps_additional_reviews_off_the_group_record():
    payload = to_comprehensive_payload(
        None,
        [
            {
                "faculty_id": 10,
                "name": "James Wheeler",
                "role_name": "fet_member",
                "form_d_ack_status": None,
                "form_d_ack_at": None,
            }
        ],
        [
            {
                "id": 9,
                "source": "form",
                "status": "submitted",
                "payload": {"header": {}},
                "doc_id": None,
                "updated_at": "2026-09-20T16:00:00.000Z",
                "submitted_at": "2026-09-19T17:00:00.000Z",
                "owner_faculty_id": 10,
                "owner_name": "James Wheeler",
                "role_name": "fet_member",
            }
        ],
    )

    assert payload["record"] is None
    assert payload["acknowledgments"][0]["status"] == "pending"
    assert payload["allMembersAcknowledged"] is False
    assert payload["additionalReviews"][0]["ownerFacultyId"] == "10"
    assert payload["additionalReviews"][0]["ownerRole"] == "Member"
    assert payload["additionalReviews"][0]["kind"] == "additional"
    assert payload["additionalReviews"][0]["submittedAt"] == "2026-09-19T17:00:00.000Z"


def test_additional_review_dto_maps_owner_fields():
    dto = to_additional_review_dto(
        {
            "id": 4,
            "source": "file",
            "status": "draft",
            "payload": None,
            "doc_id": 21,
            "updated_at": "2026-09-20T16:00:00.000Z",
            "owner_faculty_id": 8,
            "owner_name": "Edward Stone",
            "role_name": "fet_lead",
        }
    )

    assert dto is not None
    assert dto["docId"] == 21
    assert dto["ownerName"] == "Edward Stone"
    assert dto["ownerRole"] == "Lead"


def ack_row(status):
    return {"faculty_id": 1, "name": "Lead", "role_name": "fet_lead", "form_d_ack_status": status}


def test_letter_share_waits_for_a_submitted_comprehensive_review():
    assert comprehensive_share_error(None, []) == "Submit the comprehensive review before the letter can be sent"
    assert comprehensive_share_error("draft", [ack_row(True)]) == (
        "Submit the comprehensive review before the letter can be sent"
    )


def test_letter_share_waits_for_every_member_to_mark_the_comprehensive_review():
    pending = comprehensive_share_error("submitted", [ack_row(True), ack_row(None)])

    assert pending == (
        "All FET members must agree or disagree with the comprehensive review "
        "before the letter can be sent"
    )
    assert comprehensive_share_error("submitted", []) == pending
    assert comprehensive_share_error("submitted", [ack_row(True), ack_row(False)]) is None
