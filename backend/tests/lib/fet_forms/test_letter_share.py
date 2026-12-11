import pytest

from app.errors import HttpError
from app.lib.fet_forms.recommendation_letter import (
    ALL_SHARE_RECIPIENTS,
    LETTER_SENT_SQL,
    all_recipient_flags,
    parse_share_recipients,
    recipient_flags,
    to_share_dto,
    with_share,
)


def test_all_recipient_flags_sends_to_candidate_chair_and_dean():
    assert ALL_SHARE_RECIPIENTS == ["candidate", "department_chair", "dean"]
    assert all_recipient_flags() == {
        "candidate": True,
        "chair": True,
        "dean": True,
    }


def test_parse_share_recipients_keeps_known_recipients_and_requires_one():
    assert parse_share_recipients(["candidate", "dean", "candidate"]) == [
        "candidate",
        "dean",
    ]

    with pytest.raises(HttpError) as exc_info:
        parse_share_recipients(["provost"])

    assert exc_info.value.status_code == 400
    assert str(exc_info.value) == "Select at least one recipient"


def test_letter_share_payload_maps_review_send_columns():
    assert to_share_dto(
        {
            "lor_sent_at": "2026-09-21T18:00:00.000Z",
            "lor_sent_candidate": True,
            "lor_sent_chair": False,
            "lor_sent_dean": True,
        }
    ) == {
        "sentAt": "2026-09-21T18:00:00.000Z",
        "revisedAt": None,
        "sentTo": ["candidate", "dean"],
    }
    assert recipient_flags(["candidate", "department_chair"]) == {
        "candidate": True,
        "chair": True,
        "dean": False,
    }
    assert LETTER_SENT_SQL == "rv.lor_sent_at IS NOT NULL"
    assert with_share(
        {"docId": 4},
        {
            "lor_sent_candidate": True,
            "lor_sent_chair": False,
            "lor_sent_dean": False,
        },
    ) == {"docId": 4, "sentAt": None, "revisedAt": None, "sentTo": ["candidate"]}
