from datetime import date

from app.lib.dossiers.aa_review import (
    aa_decision_error,
    is_aa_cleared,
    is_aa_locked,
    needs_aa_review,
    parse_extension,
    parse_return_note,
    returned_due_date,
    submitted_aa_status,
)


def test_annual_reviews_skip_academic_affairs():
    assert needs_aa_review("annual") is False
    assert submitted_aa_status("annual") is None


def test_a_dossier_is_cleared_once_academic_affairs_approves_it():
    assert is_aa_cleared("tenure", "approved") is True
    assert is_aa_cleared("tenure", "pending") is False
    assert is_aa_cleared("tenure", "returned") is False
    assert is_aa_cleared("annual", None) is True
    assert is_aa_cleared("annual", "pending") is True


def test_fet_reviews_go_to_academic_affairs_first():
    for review_type in ("advancement", "tenure", "advancement_+_tenure"):
        assert needs_aa_review(review_type) is True
        assert submitted_aa_status(review_type) == "pending"


def test_no_review_means_no_academic_affairs_step():
    assert needs_aa_review(None) is False
    assert submitted_aa_status("") is None


def test_pending_dossiers_can_be_approved_or_returned():
    assert aa_decision_error("pending", "approve") is None
    assert aa_decision_error("pending", "return") is None
    assert aa_decision_error("pending", "undo") is not None


def test_only_approved_dossiers_can_be_pulled_back_from_the_fet():
    assert aa_decision_error("approved", "undo") is None
    assert aa_decision_error("approved", "return") is not None
    assert aa_decision_error("approved", "approve") is not None


def test_unsubmitted_or_returned_dossiers_have_no_decision():
    for status in (None, "returned"):
        for decision in ("approve", "return", "undo"):
            assert aa_decision_error(status, decision) is not None


def test_unknown_decision_is_refused():
    assert aa_decision_error("pending", "publish") is not None


def test_pending_and_approved_dossiers_are_locked_for_faculty():
    assert is_aa_locked("pending") is True
    assert is_aa_locked("approved") is True
    assert is_aa_locked("returned") is False
    assert is_aa_locked(None) is False


def test_return_note_is_required_and_trimmed():
    assert parse_return_note("  Missing CV  ") == ("Missing CV", None)
    assert parse_return_note("   ")[1] is not None
    assert parse_return_note(None)[1] is not None
    assert parse_return_note("x" * 4001)[1] is not None


def test_extension_is_optional():
    assert parse_extension(None) == (None, None)
    assert parse_extension("") == (None, None)


def test_extension_accepts_today_or_later():
    today = date(2026, 10, 27)

    assert parse_extension("2026-10-27", today=today) == (date(2026, 10, 27), None)
    assert parse_extension("2026-12-11", today=today) == (date(2026, 12, 11), None)


def test_extension_rejects_past_or_invalid_dates():
    today = date(2026, 10, 27)

    assert parse_extension("2026-10-26", today=today)[1] is not None
    assert parse_extension("next week", today=today)[1] is not None


def test_return_auto_extends_a_past_due_dossier_one_week():
    today = date(2026, 10, 27)

    assert returned_due_date("2026-08-28", None, today=today) == date(2026, 11, 3)


def test_return_auto_extends_a_due_date_inside_the_next_week():
    today = date(2026, 10, 27)

    assert returned_due_date("2026-10-30", None, today=today) == date(2026, 11, 3)


def test_return_keeps_a_due_date_at_least_a_week_away():
    today = date(2026, 10, 27)

    assert returned_due_date("2026-11-03", None, today=today) is None
    assert returned_due_date("2027-01-22", None, today=today) is None


def test_manual_extension_wins_over_the_automatic_week():
    today = date(2026, 10, 27)

    assert returned_due_date("2026-08-28", date(2026, 10, 29), today=today) == date(2026, 10, 29)


def test_no_due_date_means_no_automatic_extension():
    assert returned_due_date(None, None, today=date(2026, 10, 27)) is None
