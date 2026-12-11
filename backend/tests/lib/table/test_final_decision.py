from datetime import date

from app.lib.table.final_decision import (
    is_in_president_grace,
    is_president_default_final,
    president_default_ends_on,
)

SEMESTERS = [
    {"starts_on": "2026-08-20", "ends_on": "2026-12-15"},
    {"starts_on": "2027-01-10", "ends_on": "2027-05-05"},
]
IN_GRACE = date(2026, 12, 2)
AFTER_GRACE = date(2026, 12, 16)
DEFAULT_RECOMMEND = {
    "reviewType": "interim",
    "isAtForward": True,
    "atChangedAt": "2026-11-17T18:00:00Z",
    "isProvostForward": True,
    "isPresApprove": True,
}


def test_default_recommend_can_change_until_the_semester_ends():
    assert president_default_ends_on(DEFAULT_RECOMMEND, SEMESTERS) == date(2026, 12, 15)
    assert is_in_president_grace(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) is True
    assert is_in_president_grace(DEFAULT_RECOMMEND, SEMESTERS, date(2026, 12, 15)) is True
    assert is_in_president_grace(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) is False
    assert is_president_default_final(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) is True


def test_only_an_undecided_default_on_a_review_that_stops_at_the_president_is_in_grace():
    assert is_in_president_grace({**DEFAULT_RECOMMEND, "presChangedAt": "2026-11-20"}, SEMESTERS, IN_GRACE) is False
    assert is_in_president_grace({**DEFAULT_RECOMMEND, "reviewType": "tenure"}, SEMESTERS, IN_GRACE) is False
    assert is_in_president_grace({**DEFAULT_RECOMMEND, "endedEarlyAt": "2026-11-30"}, SEMESTERS, IN_GRACE) is False
    assert is_in_president_grace({**DEFAULT_RECOMMEND, "isPresApprove": None}, SEMESTERS, IN_GRACE) is False


def test_without_a_calendar_the_default_stays_open():
    assert president_default_ends_on(DEFAULT_RECOMMEND, []) is None
    assert is_in_president_grace(DEFAULT_RECOMMEND, [], AFTER_GRACE) is True
