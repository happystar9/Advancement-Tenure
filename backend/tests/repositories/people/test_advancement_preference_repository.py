from datetime import date

import pytest

from app.repositories.people.advancement_preference_repository import is_in_review

SEMESTERS = [{"starts_on": "2026-08-20", "ends_on": "2026-12-15"}]
IN_GRACE = date(2026, 12, 2)
AFTER_GRACE = date(2026, 12, 16)
FORWARDED = {"at_forward": True, "at_changed_at": "2026-11-17T18:00:00+00:00"}


def _row(*reviews, has_open_annual_review=False):
    return {"has_open_annual_review": has_open_annual_review, "decision_reviews": list(reviews)}


def test_no_reviews_is_between_reviews():
    assert is_in_review(_row(), SEMESTERS, IN_GRACE) is False
    assert is_in_review({}, SEMESTERS, IN_GRACE) is False


def test_an_annual_review_counts_until_its_group_review_is_submitted():
    assert is_in_review(_row(has_open_annual_review=True), SEMESTERS, IN_GRACE) is True


@pytest.mark.parametrize("review, expected", [
    ({"review_type": "tenure"}, True),
    ({"review_type": "tenure", "ended_early_at": "2026-10-01"}, False),
    ({"review_type": "tenure", "bot_approve": True}, False),
    ({"review_type": "tenure", "bot_changed_at": "2026-11-01"}, False),
    ({"review_type": "tenure", "pres_approve": False, "pres_changed_at": "2026-11-01"}, False),
    ({"review_type": "tenure", **FORWARDED, "pres_approve": True, "pres_changed_at": "2026-11-20"}, True),
    ({"review_type": "interim", **FORWARDED, "pres_approve": True, "pres_changed_at": "2026-11-20"}, False),
])
def test_other_reviews_end_at_a_final_decision(review, expected):
    assert is_in_review(_row(review), SEMESTERS, IN_GRACE) is expected


def test_a_provost_dont_recommend_still_waits_on_the_president():
    review = {"review_type": "tenure", **FORWARDED, "pres_approve": False}

    assert is_in_review(_row(review), SEMESTERS, IN_GRACE) is True


def test_an_interim_default_recommend_counts_until_the_grace_period_ends():
    review = {"review_type": "interim", **FORWARDED, "pres_approve": True}

    assert is_in_review(_row(review), SEMESTERS, IN_GRACE) is True
    assert is_in_review(_row(review), SEMESTERS, AFTER_GRACE) is False


def test_any_open_review_counts():
    finished = {"review_type": "tenure", "ended_early_at": "2026-10-01"}

    assert is_in_review(_row(finished, {"review_type": "advancement"}), SEMESTERS, IN_GRACE) is True
