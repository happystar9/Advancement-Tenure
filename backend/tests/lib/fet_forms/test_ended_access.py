from app.lib.fet_forms.ended_access import (
    ended_access_note,
    ended_access_pending_names,
    members_pending_message,
)
from app.lib.fet_forms.form_d import comprehensive_share_error, to_acknowledgment_dto
from app.lib.fet_forms.recommendation_letter import to_agreement_dto

BASE = "All FET members must agree or disagree before the letter can be sent"


def member(name, status="pending", is_access_ended=False):
    return {"name": name, "status": status, "isAccessEnded": is_access_ended}


def test_only_pending_members_with_ended_access_are_named():
    members = [
        member("Jane Doe", is_access_ended=True),
        member("Sam Lee"),
        member("Ann Roe", status="agreed", is_access_ended=True),
    ]

    assert ended_access_pending_names(members) == ["Jane Doe"]


def test_one_ended_member_reads_as_a_single_name():
    assert ended_access_note([member("Jane Doe", is_access_ended=True)]) == (
        "Waiting on Jane Doe, whose access has ended. Ask an admin to extend it or remove them from the team."
    )


def test_several_ended_members_are_listed_together():
    members = [member(name, is_access_ended=True) for name in ("Jane Doe", "Sam Lee", "Ann Roe")]

    assert ended_access_note(members).startswith("Waiting on Jane Doe, Sam Lee, and Ann Roe, whose access")
    assert ended_access_note(members[:2]).startswith("Waiting on Jane Doe and Sam Lee, whose access")


def test_the_message_is_unchanged_when_no_pending_member_has_ended_access():
    assert members_pending_message(BASE, [member("Sam Lee")]) == BASE


def test_the_message_names_the_ended_members():
    message = members_pending_message(BASE, [member("Jane Doe", is_access_ended=True)])

    assert message == f"{BASE}. Waiting on Jane Doe, whose access has ended. Ask an admin to extend it or remove them from the team."


def test_agreement_and_acknowledgment_dtos_carry_the_ended_access_flag():
    row = {"faculty_id": 5, "name": "Jane Doe", "role_name": "fet_member", "is_access_ended": True}

    assert to_agreement_dto(row)["isAccessEnded"] is True
    assert to_acknowledgment_dto(row)["isAccessEnded"] is True
    assert to_agreement_dto({**row, "is_access_ended": False})["isAccessEnded"] is False


def test_letter_share_names_a_form_d_member_whose_access_ended():
    rows = [
        {"faculty_id": 5, "name": "Jane Doe", "role_name": "fet_member", "is_access_ended": True},
        {"faculty_id": 6, "name": "Lead Person", "role_name": "fet_lead", "form_d_ack_status": True},
    ]

    error = comprehensive_share_error("submitted", rows)

    assert error is not None
    assert "Waiting on Jane Doe, whose access has ended." in error
