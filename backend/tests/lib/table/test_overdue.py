from datetime import date

from app.lib.table.overdue import (
    deadline_overdue,
    is_overdue,
    is_review_overdue,
    is_review_settled,
    is_row_settled,
)
from app.lib.table.table_rows import to_review_table_row
from app.lib.table.table_status import review_status

SEMESTERS = [{"starts_on": "2026-08-20", "ends_on": "2026-12-15"}]
IN_GRACE = date(2026, 12, 2)
AFTER_GRACE = date(2026, 12, 16)
DEFAULT_RECOMMEND = {
    "id": 4,
    "facultyId": 9,
    "reviewType": "interim",
    "isFetForward": True,
    "isAtForward": True,
    "atChangedAt": "2026-11-17T18:00:00Z",
    "isProvostForward": True,
    "isPresApprove": True,
    "dateDue": "2026-11-01",
}


def test_a_date_is_overdue_from_the_next_day_while_unfinished():
    assert is_overdue("2026-12-01", today=date(2026, 12, 1)) is False
    assert is_overdue("2026-12-01", today=date(2026, 12, 2)) is True
    assert is_overdue("2026-12-01", is_done=True, today=date(2026, 12, 2)) is False
    assert is_overdue("—", today=date(2026, 12, 2)) is False


def test_a_review_in_the_president_grace_period_is_never_overdue():
    assert is_review_settled(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) is True
    assert is_review_overdue(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) is False
    assert to_review_table_row(DEFAULT_RECOMMEND, semesters=SEMESTERS, today=IN_GRACE)["isOverdue"] is False
    assert review_status(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) == "Forwarded"


def test_a_review_after_grace_is_final_and_not_overdue():
    assert is_review_overdue(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) is False


def test_a_provost_dont_recommend_is_not_settled_and_a_sent_packet_is_not_overdue():
    item = {**DEFAULT_RECOMMEND, "isPresApprove": False, "provostChangedAt": "2026-11-20"}

    assert is_review_settled(item, SEMESTERS, IN_GRACE) is False
    assert is_review_overdue(item, SEMESTERS, IN_GRACE) is False


def test_raw_rows_settle_by_the_same_rule():
    row = {
        "review_type": "interim",
        "at_forward": True,
        "at_changed_at": "2026-11-17T18:00:00Z",
        "pres_approve": True,
    }

    assert is_row_settled(row, SEMESTERS, IN_GRACE) is True
    assert is_row_settled({"review_type": "interim"}, SEMESTERS, IN_GRACE) is False
    assert is_row_settled(None, SEMESTERS, IN_GRACE) is False


def test_deadlines_are_overdue_unless_done_or_settled():
    deadlines = {"dossierDue": "2026-09-04", "letterDue": "2026-10-16", "responseDue": "2026-12-20", "packetDue": None}
    today = date(2026, 12, 2)

    assert deadline_overdue(deadlines, ("dossierDue",), False, today) == {
        "dossierDue": False,
        "letterDue": True,
        "responseDue": False,
        "packetDue": False,
    }
    assert not any(deadline_overdue(deadlines, (), True, today).values())
    assert not any(deadline_overdue(None, (), False, today).values())
