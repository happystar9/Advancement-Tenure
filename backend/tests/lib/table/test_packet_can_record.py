from datetime import date

import pytest

from app.lib.table.table_rows import to_review_table_row

SEMESTERS = [{"starts_on": "2026-08-20", "ends_on": "2026-12-15"}]
IN_GRACE = date(2026, 12, 2)
AFTER_GRACE = date(2026, 12, 16)
SENT = {"id": 1, "facultyId": 2, "isAtForward": True, "atChangedAt": "2026-11-17T18:00:00Z"}
INTERIM_DEFAULT = {**SENT, "reviewType": "interim", "isPresApprove": True}
BOARD_BOUND = {**SENT, "reviewType": "tenure", "isPresApprove": True}


def row_for(item, today=IN_GRACE):
    return to_review_table_row(item, semesters=SEMESTERS, today=today)


@pytest.mark.parametrize("item", [
    INTERIM_DEFAULT,
    BOARD_BOUND,
    {**BOARD_BOUND, "presChangedAt": "2026-11-20T00:00:00Z"},
    {**SENT, "reviewType": "interim", "isPresApprove": None, "provostChangedAt": "2026-11-20T00:00:00Z"},
])
def test_open_reviews_can_still_be_recorded(item):
    row = row_for(item)

    assert row["canRecord"] is True
    assert row["hasFinalDecision"] is False


@pytest.mark.parametrize("item, today", [
    ({**INTERIM_DEFAULT, "presChangedAt": "2026-11-20T00:00:00Z"}, IN_GRACE),
    (INTERIM_DEFAULT, AFTER_GRACE),
    ({**BOARD_BOUND, "isBotApprove": True, "botChangedAt": "2026-11-25T00:00:00Z"}, IN_GRACE),
    ({**BOARD_BOUND, "isPresApprove": False, "presChangedAt": "2026-11-20T00:00:00Z"}, IN_GRACE),
    ({**BOARD_BOUND, "endedEarlyAt": "2026-11-20T00:00:00Z"}, IN_GRACE),
])
def test_final_reviews_lock_the_provost_and_president(item, today):
    row = row_for(item, today)

    assert row["canRecord"] is False
    assert row["hasFinalDecision"] is True


def test_a_packet_not_yet_sent_cannot_be_recorded():
    assert row_for({"id": 1, "facultyId": 2})["canRecord"] is False
