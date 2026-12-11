from datetime import date

import pytest

from app.lib.table.fet_step import (
    fet_group_id,
    fet_step_fields,
    fet_step_id,
)
from app.lib.table.final_decision import has_final_decision
from app.lib.table.table_rows import to_review_table_row

DEADLINES = {
    "letterDue": "2026-10-09",
    "responseDue": "2026-10-23",
    "packetDue": "2026-12-04",
}

LETTER_DONE = {
    "observationCount": 2,
    "hasComprehensiveReview": True,
    "hasFetLetter": True,
    "allFetMembersAgreed": True,
}


@pytest.mark.parametrize("item, expected", [
    ({"unreviewedDossierCount": 2}, "dossier"),
    ({"unreviewedDossierCount": 2, "observationCount": 3}, "dossier"),
    ({}, "observation"),
    ({"observationCount": 1}, "comprehensive"),
    ({"observationCount": 1, "hasComprehensiveReview": True}, "letter"),
    ({**LETTER_DONE, "allFetMembersAgreed": False}, "letter"),
    (LETTER_DONE, "responses"),
    ({**LETTER_DONE, "hasResponse": True}, "packet"),
    ({"isFetForward": True}, "forwarded"),
    ({"unreviewedDossierCount": 2, "isFetForward": True}, "forwarded"),
    ({"isAtForward": True}, "forwarded"),
])
def test_fet_step_id_walks_the_fet_steps_in_order(item, expected):
    assert fet_step_id(item) == expected


def test_early_steps_use_the_letter_deadline():
    before = fet_step_fields({}, DEADLINES, today=date(2026, 10, 9))
    after = fet_step_fields({"observationCount": 1}, DEADLINES, today=date(2026, 10, 10))

    assert before["fetStepDue"] == "2026-10-09"
    assert before["isBehind"] is False
    assert before["pace"] == "On track"
    assert after["fetStep"] == "comprehensive"
    assert after["isBehind"] is True
    assert after["pace"] == "Behind"


def test_dossier_review_uses_the_letter_deadline():
    fields = fet_step_fields({"unreviewedDossierCount": 1}, DEADLINES, today=date(2026, 10, 10))

    assert fields["fetStepLabel"] == "Review faculty dossier"
    assert fields["fetStepDue"] == "2026-10-09"
    assert fields["isBehind"] is True


def test_step_fields_carry_the_panel_deadlines():
    fields = fet_step_fields({}, {**DEADLINES, "dossierDue": "2026-08-28"})

    assert fields["fetDeadlines"] == DEADLINES


def test_later_steps_use_their_own_deadline():
    responses = fet_step_fields(LETTER_DONE, DEADLINES, today=date(2026, 10, 20))
    packet = fet_step_fields({**LETTER_DONE, "hasResponse": True}, DEADLINES, today=date(2026, 12, 5))

    assert responses["fetStepDue"] == "2026-10-23"
    assert responses["isBehind"] is False
    assert packet["fetStepDue"] == "2026-12-04"
    assert packet["isBehind"] is True


def test_forwarded_packets_and_missing_calendars_are_never_behind():
    forwarded = fet_step_fields({"isFetForward": True}, DEADLINES, today=date(2027, 6, 1))
    no_calendar = fet_step_fields({}, None, today=date(2027, 6, 1))

    assert forwarded["isBehind"] is False
    assert forwarded["fetStepDue"] == "—"
    assert no_calendar["isBehind"] is False
    assert no_calendar["fetStepDue"] == "—"


def test_review_rows_only_carry_step_fields_for_fet_tables():
    review = {"id": 8, "facultyId": 2, "reviewType": "advancement", "deadlines": DEADLINES}

    assert "fetStep" not in to_review_table_row(review)
    assert to_review_table_row(review, has_fet=True)["fetStep"] == "observation"
    assert to_review_table_row(review, has_fet=True)["fetStepDue"] == "2026-10-09"


def test_step_fields_carry_the_admin_extensions():
    fields = fet_step_fields({"dueExtensions": {"packetDue": "2026-12-11"}}, DEADLINES)

    assert fields["fetDueExtensions"]["packetDue"] == "2026-12-11"
    assert fields["fetDueExtensions"]["letterDue"] is None


APPROVED = {"aaStatus": "approved"}


@pytest.mark.parametrize("item, expected", [
    ({}, "dossier"),
    ({"aaStatus": "pending"}, "dossier"),
    ({**LETTER_DONE, "aaStatus": "returned"}, "dossier"),
    (APPROVED, "observations"),
    ({**APPROVED, "unreviewedDossierCount": 2}, "observations"),
    ({**APPROVED, "observationCount": 1}, "observations"),
    ({**APPROVED, "observationCount": 1, "hasComprehensiveReview": True}, "letter"),
    ({**APPROVED, **LETTER_DONE}, "letter"),
    ({**APPROVED, **LETTER_DONE, "hasResponse": True}, "letter"),
    ({"isFetForward": True}, "needs-forwarding"),
    ({"isFetForward": True, "atRecommend": True}, "needs-forwarding"),
    ({"isFetForward": True, "atRecommend": False, "isAtForward": True}, "awaiting-decisions"),
    ({"isFetForward": True, "atRecommend": True, "isAtForward": True, "isProvostForward": True}, "awaiting-decisions"),
    ({"isFetForward": True, "isAtForward": True, "isPresApprove": True, "type": "interim"}, "awaiting-decisions"),
    ({"isFetForward": True, "isAtForward": True, "isPresApprove": True, "type": "tenure"}, "awaiting-board"),
    ({"isFetForward": True, "isAtForward": True, "isPresApprove": None, "type": "tenure"}, "awaiting-decisions"),
    # A President Don't Recommend ends a Board-bound review, so it never waits on the Board.
    ({"isFetForward": True, "isAtForward": True, "isPresApprove": False, "presChangedAt": "2026-11-20", "type": "tenure"}, "awaiting-decisions"),
])
def test_fet_group_id_sorts_teams_into_the_six_progress_groups(item, expected):
    assert fet_group_id(item) == expected


FORWARDED = {"isFetForward": True, "atRecommend": True, "isAtForward": True}


@pytest.mark.parametrize("item, expected", [
    ({}, False),
    (FORWARDED, False),
    ({**FORWARDED, "isProvostForward": True, "provostChangedAt": "2026-11-01"}, False),
    ({**FORWARDED, "isProvostForward": False, "provostChangedAt": "2026-11-01"}, False),
    ({**FORWARDED, "isProvostForward": True, "isPresApprove": True}, True),
    ({**FORWARDED, "atChangedAt": "2026-11-17", "isProvostForward": True, "isPresApprove": True}, False),
    ({**FORWARDED, "atChangedAt": "2026-11-17", "isPresApprove": True, "presChangedAt": "2026-11-20"}, True),
    ({**FORWARDED, "isProvostForward": True, "isPresApprove": False, "presChangedAt": "2026-11-02"}, True),
    ({**FORWARDED, "isBotApprove": True}, True),
    ({"endedEarlyAt": "2026-11-19"}, True),
    ({**FORWARDED, "endedEarlyAt": "2026-11-19"}, True),
])
def test_has_final_decision_waits_for_the_president_or_board(item, expected):
    assert has_final_decision(item) is expected


def test_step_fields_carry_the_group_and_calendar_packet_due():
    fields = fet_step_fields(APPROVED, DEADLINES)

    assert fields["fetGroup"] == "observations"
    assert fields["fetPacketDue"] == "2026-12-04"
    assert fet_step_fields({}, None)["fetPacketDue"] == "—"


BOARD_BOUND = {**FORWARDED, "reviewType": "tenure", "isProvostForward": True, "isPresApprove": True}


@pytest.mark.parametrize("item, expected", [
    ({**BOARD_BOUND, "atChangedAt": "2026-11-17"}, False),
    ({**BOARD_BOUND, "presChangedAt": "2026-11-20"}, False),
    ({**BOARD_BOUND, "botChangedAt": "2026-12-01"}, True),
    ({**BOARD_BOUND, "isBotApprove": True}, True),
    ({**BOARD_BOUND, "endedEarlyAt": "2026-11-19"}, True),
    ({**BOARD_BOUND, "isPresApprove": False, "presChangedAt": "2026-11-20"}, True),
    ({**BOARD_BOUND, "isPresApprove": False, "presChangedAt": "2026-11-20", "botChangedAt": "2026-12-01"}, True),
    ({**BOARD_BOUND, "reviewType": "interim", "presChangedAt": "2026-11-20"}, True),
])
def test_a_board_bound_review_stays_open_until_the_board_or_a_president_denial(item, expected):
    assert has_final_decision(item) is expected


def test_step_and_packet_overdue_flags_follow_the_shared_rule():
    late = fet_step_fields({}, DEADLINES, today=date(2026, 12, 7))
    forwarded = fet_step_fields({"isFetForward": True}, DEADLINES, today=date(2026, 12, 7))
    ended = fet_step_fields({"endedEarlyAt": "2026-11-01"}, DEADLINES, today=date(2026, 12, 7))

    assert late["isFetStepOverdue"] is True
    assert late["isFetPacketOverdue"] is True
    assert forwarded["isFetPacketOverdue"] is False
    assert ended["isFetStepOverdue"] is False
    assert ended["isFetPacketOverdue"] is False
    assert ended["pace"] == "On track"


def test_panel_deadlines_carry_overdue_flags():
    sent = fet_step_fields({"letterSentAt": "2026-10-01"}, DEADLINES, today=date(2026, 10, 30))

    assert sent["fetDeadlineOverdue"] == {"letterDue": False, "responseDue": True, "packetDue": False}
