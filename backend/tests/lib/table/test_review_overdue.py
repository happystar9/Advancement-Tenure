from datetime import date

import pytest

from app.lib.table.table_format import is_past_due
from app.lib.table.table_rows import to_faculty_table_row, to_review_table_row
from app.lib.table.overdue import is_review_overdue
from app.lib.table.table_status import review_status

DUE = {"id": 3, "facultyId": 8, "reviewType": "tenure", "dateDue": "2026-12-01"}


def test_a_due_date_is_past_from_the_next_day():
    assert is_past_due("2026-12-01", date(2026, 12, 1)) is False
    assert is_past_due("2026-12-01", date(2026, 12, 2)) is True
    assert is_past_due(None, date(2026, 12, 2)) is False


@pytest.mark.parametrize("item, expected", [
    (DUE, True),
    ({**DUE, "dueExtendedTo": "2026-12-10"}, False),
    ({**DUE, "endedEarlyAt": "2026-11-20"}, False),
    ({**DUE, "isBotApprove": True}, False),
    ({**DUE, "isPresApprove": False, "presChangedAt": "2026-11-20"}, False),
    ({**DUE, "reviewType": "interim", "isAtForward": True, "isPresApprove": True, "presChangedAt": "2026-11-20"}, False),
    ({**DUE, "isAtForward": True, "isPresApprove": True}, True),
])
def test_only_an_unfinished_review_is_overdue(item, expected):
    assert is_review_overdue(item, (), date(2026, 12, 2)) is expected


def test_finished_statuses_win_over_overdue():
    today = date(2026, 12, 2)

    assert review_status(DUE, (), today) == "Overdue"
    assert review_status({**DUE, "isBotApprove": True}, (), today) == "Approved"
    assert review_status({**DUE, "endedEarlyAt": "2026-11-20"}, (), today) == "Ended early by admin"
    assert review_status({**DUE, "isPresApprove": False, "presChangedAt": "2026-11-20"}, (), today) == "Not approved"


def test_a_packet_sent_to_a_t_is_not_overdue_or_needs_action():
    today = date(2026, 12, 2)
    sent = {**DUE, "isFetForward": True, "hasFetLetter": True}
    row = to_review_table_row(sent, today=today)

    assert is_review_overdue(sent, (), today) is False
    assert review_status(sent, (), today) == "At A&T"
    assert row["isOverdue"] is False
    assert row["isDueOverdue"] is False
    assert row["isNeedsAction"] is False


def test_rows_carry_the_overdue_flag():
    today = date(2026, 12, 2)
    review_row = to_review_table_row(DUE, today=today)
    faculty_row = to_faculty_table_row({"id": 8, "latestReview": {**DUE, "type": "tenure"}}, today=today)

    assert review_row["isOverdue"] is True
    assert review_row["isNeedsAction"] is True
    assert faculty_row["isOverdue"] is True
    assert to_review_table_row(DUE, today=date(2026, 12, 1))["isOverdue"] is False


@pytest.mark.parametrize("item, expected", [
    ({}, False),
    ({"isAtForward": True}, True),
    ({"isAtForward": True, "endedEarlyAt": "2026-11-20"}, False),
])
def test_packet_rows_say_whether_a_position_can_be_recorded(item, expected):
    assert to_review_table_row({"id": 1, "facultyId": 2, **item})["canRecord"] is expected
