from datetime import date

import pytest

from app.lib.dossiers.dossier_finished import is_dossier_finished, is_review_done, is_review_open

SUBMITTED = {"submittedAt": "2026-09-01T12:00:00Z"}
UNSUBMITTED = {"submittedAt": None}
FORWARDED = {"type": "interim", "fet_forward": True, "at_forward": True, "provost_forward": True}
DECIDED = {"pres_changed_at": "2026-11-20"}
FALL = [{"academic_year": 2026, "term": "fall", "starts_on": "2026-08-26", "ends_on": "2026-12-17"}]


@pytest.mark.parametrize("review, expected", [
    ({"type": "interim"}, False),
    ({**FORWARDED, **DECIDED, "pres_approve": True}, True),
    ({**FORWARDED, **DECIDED, "type": "tenure", "pres_approve": True}, False),
    ({**FORWARDED, "type": "tenure", "pres_approve": True, "bot_approve": True}, True),
    ({**FORWARDED, "pres_approve": False, "pres_changed_at": "2026-11-01"}, True),
    ({**FORWARDED, "type": "tenure", "pres_approve": False, "pres_changed_at": "2026-11-01"}, True),
    ({**FORWARDED, "provost_forward": False, "pres_approve": None}, False),
    ({**FORWARDED, **DECIDED, "provost_forward": False, "pres_approve": True}, True),
    ({**FORWARDED, "type": "tenure", "pres_approve": True, "bot_approve": False, "bot_changed_at": "2026-12-01"}, True),
])
def test_a_review_is_done_once_approved_or_turned_down(review, expected):
    assert is_review_done(review) is expected


def test_a_president_default_is_not_a_denial():
    assert is_review_done({**FORWARDED, "pres_approve": None, "pres_changed_at": None}) is False


def test_a_president_default_recommend_is_final_after_the_a_and_t_semester_ends():
    review = {**FORWARDED, "at_changed_at": "2026-10-01", "pres_approve": True}

    assert is_review_done(review, FALL, date(2026, 12, 17)) is False
    assert is_review_done(review, FALL, date(2026, 12, 18)) is True


def test_a_president_default_recommend_stays_open_without_a_calendar():
    review = {**FORWARDED, "at_changed_at": "2026-10-01", "pres_approve": True}

    assert is_review_done(review, [], date(2030, 1, 1)) is False


def test_a_board_bound_default_recommend_still_waits_for_the_board():
    review = {**FORWARDED, "type": "tenure", "at_changed_at": "2026-10-01", "pres_approve": True}

    assert is_review_done(review, FALL, date(2027, 1, 5)) is False


def test_an_ended_review_finishes_its_dossier_even_when_unsubmitted():
    assert is_dossier_finished(UNSUBMITTED, {"type": "tenure", "ended_early_at": "2026-11-19"}) is True
    assert is_dossier_finished(SUBMITTED, {"type": "tenure", "ended_early_at": "2026-11-19"}) is True


def test_an_open_review_keeps_its_dossier():
    assert is_dossier_finished(UNSUBMITTED, {"type": "tenure"}) is False
    assert is_dossier_finished(SUBMITTED, {"type": "tenure", "fet_forward": True}) is False


def test_a_dossier_with_no_review_is_not_finished():
    assert is_dossier_finished(SUBMITTED, None) is False


@pytest.mark.parametrize("review, expected", [
    ({"type": "interim"}, True),
    ({"type": "interim", "ended_early_at": "2026-11-30T12:00:00Z"}, False),
    ({**FORWARDED, **DECIDED, "pres_approve": True}, False),
    ({**FORWARDED, **DECIDED, "type": "tenure", "pres_approve": True}, True),
    (None, False),
])
def test_is_review_open(review, expected):
    assert is_review_open(review) is expected
