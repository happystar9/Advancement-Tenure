from datetime import datetime, timedelta, timezone

from app.lib.banner.banner_sync import is_scheduled_run_due, latest_slot

# 2026-11-16 05:00 in Denver (MST, UTC-7) is 12:00 UTC.
SLOT = datetime(2026, 11, 16, 12, 0, tzinfo=timezone.utc)


def test_the_slot_is_this_morning_once_it_has_passed():
    assert latest_slot(SLOT + timedelta(hours=3)) == SLOT


def test_the_slot_is_yesterday_morning_before_it_passes():
    assert latest_slot(SLOT - timedelta(minutes=1)) == SLOT - timedelta(days=1)


def test_due_when_nothing_was_tried_since_the_slot():
    assert is_scheduled_run_due(SLOT + timedelta(minutes=5), SLOT - timedelta(days=1))


def test_any_attempt_today_waits_for_tomorrow_even_a_failed_one():
    tried = SLOT + timedelta(minutes=5)

    assert not is_scheduled_run_due(SLOT + timedelta(hours=12), tried)
    assert is_scheduled_run_due(SLOT + timedelta(days=1), tried)


def test_due_on_a_fresh_database():
    assert is_scheduled_run_due(SLOT + timedelta(minutes=1), None)
