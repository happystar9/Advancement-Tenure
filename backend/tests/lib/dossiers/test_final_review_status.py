from datetime import date

from app.lib.dossiers.dossier_walk import faculty_walk, final_review_status


def review(**flags):
    base = {
        "has_fet": False,
        "fet_forward": False,
        "provost_forward": None,
        "pres_approve": None,
        "bot_approve": None,
    }
    base.update(flags)

    return base


SEMESTERS = [{"starts_on": "2026-08-24", "ends_on": "2026-12-18"}]


def test_final_review_is_done_after_a_president_decision_following_a_provost_not_recommend():
    decided = review(
        type="interim",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        provost_forward=False,
        pres_approve=True,
        pres_changed_at="2026-11-01",
    )

    assert final_review_status(decided) == "done"


def test_final_review_is_done_after_a_president_denial_even_when_board_bound():
    denied = review(
        type="advancement",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        provost_forward=True,
        pres_approve=False,
        pres_changed_at="2026-11-01",
    )

    assert final_review_status(denied) == "done"


def test_board_bound_recommend_waits_for_the_board():
    recommended = review(
        type="advancement",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        provost_forward=True,
        pres_approve=True,
        pres_changed_at="2026-11-01",
    )

    assert final_review_status(recommended) == "waiting"
    assert final_review_status({**recommended, "bot_approve": True, "bot_changed_at": "2026-12-01"}) == "done"


def test_board_decision_after_a_president_denial_is_done():
    overruled = review(
        type="advancement",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        pres_approve=False,
        pres_changed_at="2026-11-01",
        bot_approve=True,
        bot_changed_at="2026-12-01",
    )

    assert final_review_status(overruled) == "done"


def test_interim_automatic_recommend_waits_through_the_president_grace_period():
    defaulted = review(
        type="interim",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        pres_approve=True,
    )

    assert final_review_status(defaulted, SEMESTERS, date(2026, 12, 1)) == "waiting"
    assert final_review_status(defaulted, SEMESTERS, date(2026, 12, 19)) == "done"


def test_faculty_walk_passes_the_calendar_to_the_final_review():
    defaulted = review(
        type="interim",
        fet_forward=True,
        at_forward=True,
        at_changed_at="2026-10-01",
        pres_approve=True,
    )

    during = faculty_walk(defaulted, is_submitted=True, today=date(2026, 12, 1), semesters=SEMESTERS)
    after = faculty_walk(defaulted, is_submitted=True, today=date(2026, 12, 19), semesters=SEMESTERS)

    assert during["finalReview"] == "waiting"
    assert after["finalReview"] == "done"


def test_ended_early_review_stays_ended():
    assert final_review_status(review(ended_early_at="2026-11-19", pres_approve=True)) == "ended"
