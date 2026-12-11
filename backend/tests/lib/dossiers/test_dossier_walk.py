from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from app.lib.dossiers.dossier_walk import (
    due_date_has_passed,
    faculty_walk,
    fet_assigned_on,
    letter_status,
    walk_dues,
    walk_status,
)


def review(**flags):
    base = {
        "has_fet": False,
        "has_response": False,
        "lor_sent_candidate": False,
        "fet_forward": False,
        "provost_forward": False,
        "pres_approve": False,
        "bot_approve": False,
        "date_due": None,
        "lor_sent_at": None,
    }
    base.update(flags)

    return base


def test_needs_the_dossier_when_no_review_exists():
    assert walk_status(None) == {
        "edit": "action",
        "respond": "idle",
        "finalReview": "idle",
    }


def test_keeps_the_dossier_open_until_it_is_submitted():
    status = walk_status(review(has_fet=True), is_submitted=False)

    assert status == {
        "edit": "action",
        "respond": "idle",
        "finalReview": "idle",
    }


def test_keeps_edit_open_after_share_while_the_fet_works():
    status = walk_status(review(has_fet=True), is_submitted=True)

    assert status["edit"] == "action"
    assert status["respond"] == "waiting"
    assert status["finalReview"] == "idle"


def test_asks_for_a_response_after_the_letter_is_shared():
    status = walk_status(review(has_fet=True, lor_sent_candidate=True), is_submitted=True)

    assert status["respond"] == "action"


def test_marks_the_response_done_after_the_candidate_submits():
    status = walk_status(
        review(has_fet=True, lor_sent_candidate=True, has_response=True),
        is_submitted=True,
    )

    assert status["respond"] == "done"
    assert status["edit"] == "action"


def test_final_review_cannot_be_done_before_response():
    status = walk_status(
        review(
            has_fet=True,
            lor_sent_candidate=True,
            has_response=False,
            provost_forward=True,
        ),
        is_submitted=True,
    )

    assert status["respond"] == "action"
    assert status["finalReview"] == "waiting"


def test_waits_on_final_review_until_administration_finishes():
    waiting = walk_status(review(provost_forward=True), is_submitted=True)
    done = walk_status(
        review(
            has_response=True,
            fet_forward=True,
            provost_forward=True,
            pres_approve=True,
            bot_approve=True,
        ),
        is_submitted=True,
    )

    submitted = walk_status(review(fet_forward=True), is_submitted=True)

    assert submitted["finalReview"] == "waiting"
    assert waiting["finalReview"] == "waiting"
    assert done["finalReview"] == "done"
    assert done["edit"] == "action"


def test_interim_final_review_completes_at_president_without_board():
    waiting = walk_status(
        review(
            type="interim",
            fet_forward=True,
            provost_forward=True,
            pres_approve=False,
        ),
        is_submitted=True,
    )
    done = walk_status(
        review(
            type="interim",
            fet_forward=True,
            provost_forward=True,
            pres_approve=True,
            bot_approve=False,
        ),
        is_submitted=True,
    )
    advancement_waiting = walk_status(
        review(
            type="advancement_+_interim",
            fet_forward=True,
            at_forward=True,
            provost_forward=True,
            pres_approve=True,
            bot_approve=False,
        ),
        is_submitted=True,
    )

    assert waiting["finalReview"] == "waiting"
    assert done["finalReview"] == "done"
    assert advancement_waiting["finalReview"] == "waiting"


def test_walk_dues_use_review_due_and_letter_response_window():
    assert walk_dues(None) == {"editDue": None, "respondDue": None}
    assert walk_dues(review(date_due="2027-05-09")) == {
        "editDue": "2027-05-09",
        "respondDue": None,
    }
    assert walk_dues(
        review(date_due="2027-05-09", lor_sent_at="2026-09-18T18:00:00.000Z")
    ) == {
        "editDue": "2027-05-09",
        "respondDue": "2026-10-02T18:00:00.000Z",
    }


def test_calendar_deadlines_control_dossier_walk_dates_and_lock_status():
    current = review(date_due="2026-12-01", lor_sent_at="2026-09-20T18:00:00Z")
    deadlines = {"dossierDue": "2027-01-22", "responseDue": "2027-03-19"}
    before = faculty_walk(current, today=date(2026, 12, 2), deadlines=deadlines)
    after = faculty_walk(current, today=date(2027, 1, 23), deadlines=deadlines)
    assert before["edit"] == "action"
    assert before["editDue"] == "2027-01-22"
    assert before["respondDue"] == "2027-03-19"
    assert after["edit"] == "action"
    assert after["isPastDue"] is True
    assert current["date_due"] == "2026-12-01"  # The stored review is not mutated.


def test_fet_assigned_on_uses_the_review_start_date():
    assert fet_assigned_on(None) is None
    assert fet_assigned_on(review(date_started="2026-09-08")) is None
    assert (
        fet_assigned_on(review(has_fet=True, date_started="2026-09-08"))
        == "2026-09-08"
    )


def test_letter_status_is_empty_without_a_review():
    assert letter_status(None) == {
        "isShared": False,
        "hasMyResponse": False,
        "hasChairResponse": False,
        "hasDeanResponse": False,
    }


def test_letter_status_reports_each_response_separately():
    status = letter_status(
        review(
            lor_sent_candidate=True,
            has_candidate_response=True,
            has_chair_response=False,
            has_dean_response=True,
        )
    )

    assert status == {
        "isShared": True,
        "hasMyResponse": True,
        "hasChairResponse": False,
        "hasDeanResponse": True,
    }


def test_faculty_walk_includes_tones_and_dues():
    payload = faculty_walk(
        review(
            has_fet=True,
            lor_sent_candidate=True,
            date_due="2027-05-09",
            lor_sent_at="2026-09-18T18:00:00.000Z",
        ),
        is_submitted=True,
        today=date(2026, 10, 5),
    )

    assert payload["edit"] == "action"
    assert payload["respond"] == "action"
    assert payload["editDue"] == "2027-05-09"
    assert payload["respondDue"] == "2026-10-02T18:00:00.000Z"


def test_keeps_edit_open_after_the_due_date_before_academic_affairs():
    payload = faculty_walk(
        review(date_due="2026-01-01"),
        is_submitted=False,
        today=date(2026, 10, 5),
    )

    assert payload["edit"] == "action"
    assert payload["respond"] == "idle"
    assert payload["isPastDue"] is True


def test_due_date_has_passed_treats_a_missing_date_as_open():
    assert due_date_has_passed(None, today=date(2026, 10, 5)) is False
    assert due_date_has_passed(review(), today=date(2026, 10, 5)) is False
    assert due_date_has_passed(review(date_due="2026-10-06"), today=date(2026, 10, 5)) is False
    assert due_date_has_passed(review(date_due=date(2026, 10, 5)), today=date(2026, 10, 5)) is False
    assert due_date_has_passed(review(date_due=date(2026, 10, 5)), today=date(2026, 10, 6)) is True


def test_closes_editing_while_academic_affairs_has_the_dossier():
    pending = walk_status(review(type="advancement"), is_submitted=True, aa_status="pending")
    approved = walk_status(review(type="advancement"), is_submitted=True, aa_status="approved")

    assert pending["edit"] == "done"
    assert approved["edit"] == "done"


def test_reopens_editing_when_academic_affairs_returns_the_dossier():
    status = walk_status(review(type="advancement"), is_submitted=True, aa_status="returned")

    assert status["edit"] == "action"


def test_aa_status_locks_even_when_the_newest_review_is_annual():
    status = walk_status(review(type="annual"), is_submitted=True, aa_status="pending")

    assert status["edit"] == "done"


def denver(year, month, day, hour, minute):
    return datetime(year, month, day, hour, minute, tzinfo=ZoneInfo("America/Denver"))


def test_fet_dossiers_close_at_five_pm_mountain_on_the_due_date():
    current = review(type="interim", date_due="2027-01-22")

    assert due_date_has_passed(current, today=denver(2027, 1, 22, 16, 59)) is False
    assert due_date_has_passed(current, today=denver(2027, 1, 22, 17, 0)) is False
    assert due_date_has_passed(current, today=denver(2027, 1, 22, 17, 1)) is True


def test_five_pm_cutoff_uses_mountain_time_for_utc_clocks():
    current = review(type="advancement", date_due="2027-01-22")

    assert due_date_has_passed(current, today=datetime(2027, 1, 22, 23, 59, tzinfo=timezone.utc)) is False
    assert due_date_has_passed(current, today=datetime(2027, 1, 23, 0, 30, tzinfo=timezone.utc)) is True


def test_annual_dossiers_stay_open_until_the_end_of_the_due_date():
    current = review(type="annual", date_due="2027-04-15")

    assert due_date_has_passed(current, today=denver(2027, 4, 15, 23, 0)) is False
    assert due_date_has_passed(current, today=denver(2027, 4, 16, 0, 1)) is True


def test_faculty_walk_reports_past_due_after_the_five_pm_cutoff():
    current = review(type="interim")
    deadlines = {"dossierDue": "2027-01-22"}
    before = faculty_walk(current, today=denver(2027, 1, 22, 16, 0), deadlines=deadlines)
    after = faculty_walk(current, today=denver(2027, 1, 22, 17, 30), deadlines=deadlines)

    assert before["isPastDue"] is False
    assert before["edit"] == "action"
    assert after["isPastDue"] is True
    assert after["edit"] == "action"


def test_walk_marks_an_unshared_dossier_overdue_after_its_due_date():
    deadlines = {"dossierDue": "2026-09-04"}
    today = date(2026, 9, 5)

    assert faculty_walk(review(), deadlines=deadlines, today=today)["isEditOverdue"] is True
    assert faculty_walk(review(), is_submitted=True, deadlines=deadlines, today=today)["isEditOverdue"] is False
    assert faculty_walk(review(), deadlines=deadlines, today=date(2026, 9, 4))["isEditOverdue"] is False
    assert faculty_walk(
        review(ended_early_at="2026-09-01"), deadlines=deadlines, today=today,
    )["isEditOverdue"] is False

