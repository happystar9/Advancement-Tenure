import re

import pytest

from app.errors import HttpError
from app.lib.fet_forms.recommendation_letter import (
    LETTER_ALL_AGREED_SQL,
    all_members_agreed,
    parse_agreement_status,
    stored_approval_status,
    to_agreement_dto,
    to_letter_payload,
)


def test_parse_agreement_status_accepts_agreed_and_disagreed():
    assert parse_agreement_status("Agreed") == "agreed"
    assert parse_agreement_status("acknowledged") == "agreed"
    assert parse_agreement_status("Disagreed") == "disagreed"


def test_parse_agreement_status_rejects_unknown_stances():
    with pytest.raises(HttpError) as exc_info:
        parse_agreement_status("pending")

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "Invalid acknowledgment status"


def test_stored_approval_status_stores_agreed_true_disagreed_false():
    assert stored_approval_status("agreed") is True
    assert stored_approval_status("acknowledged") is True
    assert stored_approval_status("disagreed") is False
    assert stored_approval_status("pending") is None


def test_letter_agreement_payload_maps_fet_roster_rows_and_all_acknowledged():
    agreements = [
        to_agreement_dto(
            {
                "faculty_id": 6,
                "name": "Robert Grant",
                "role_name": "fet_lead",
                "lor_approval_status": True,
                "lor_approval_decided_at": "2026-09-21T16:00:00.000Z",
            }
        ),
        to_agreement_dto(
            {
                "faculty_id": 10,
                "name": "James Wheeler",
                "role_name": "fet_member",
                "lor_approval_status": None,
                "lor_approval_decided_at": None,
            }
        ),
    ]

    assert agreements[0] == {
        "facultyId": "6",
        "name": "Robert Grant",
        "role": "Lead",
        "status": "agreed",
        "decidedAt": "2026-09-21T16:00:00.000Z",
        "isAccessEnded": False,
    }
    assert agreements[1]["status"] == "pending"
    assert (
        to_agreement_dto(
            {
                "faculty_id": 4,
                "name": "Thomas Barnes",
                "role_name": "fet_member",
                "lor_approval_status": False,
                "lor_approval_decided_at": "2026-09-21T16:05:00.000Z",
            }
        )["status"]
        == "disagreed"
    )
    assert all_members_agreed(agreements) is False
    assert all_members_agreed([{"status": "agreed"}, {"status": "disagreed"}]) is True
    assert all_members_agreed([]) is False


def test_letter_agreement_payload_attaches_agreements_to_the_letter_payload():
    payload = to_letter_payload(
        {
            "id": 3,
            "review_id": 5,
            "doc_id": 44,
            "doc_name": "FET Letter.pdf",
            "updated_at": "2026-09-18T18:00:00.000Z",
            "uploaded_by": "Robert Grant",
        },
        [],
    )

    assert payload["docId"] == 44
    assert payload["agreements"] == []
    assert payload["allMembersAcknowledged"] is False
    assert payload["allFeedbackReceived"] is False
    assert payload["isPacketClosed"] is False
    assert re.search(r"fac_review", LETTER_ALL_AGREED_SQL)
    assert re.search(r"lor_approval_status", LETTER_ALL_AGREED_SQL)


def test_letter_payload_is_closed_after_the_packet_is_sent_or_the_review_ends_early():
    sent = to_letter_payload(None, [], is_packet_submitted=True)
    ended = to_letter_payload(None, [], is_packet_closed=True)

    assert (sent["isPacketSubmitted"], sent["isPacketClosed"]) == (True, True)
    assert (ended["isPacketSubmitted"], ended["isPacketClosed"]) == (False, True)
