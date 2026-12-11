from datetime import datetime, timezone

from app.lib.audit.audit_labels import (
    find_unusual_reasons,
    is_after_hours,
    reason_badges,
)

# 2026-10-28 is a Wednesday. Mountain Time is UTC-6 on that date.
WEDNESDAY_NOON = datetime(2026, 10, 28, 18, 0, tzinfo=timezone.utc)
WEDNESDAY_6AM = datetime(2026, 10, 28, 12, 0, tzinfo=timezone.utc)
WEDNESDAY_7AM = datetime(2026, 10, 28, 13, 0, tzinfo=timezone.utc)
WEDNESDAY_7PM = datetime(2026, 10, 29, 1, 0, tzinfo=timezone.utc)
SATURDAY_NOON = datetime(2026, 10, 31, 18, 0, tzinfo=timezone.utc)

KNOWN_ACTOR = {"personName": "Leo Griffith", "isUnusual": False}


def test_is_after_hours_uses_mountain_time_business_hours():
    assert is_after_hours(WEDNESDAY_NOON) is False
    assert is_after_hours(WEDNESDAY_7AM) is False
    assert is_after_hours(WEDNESDAY_6AM) is True
    assert is_after_hours(WEDNESDAY_7PM) is True


def test_is_after_hours_flags_weekends():
    assert is_after_hours(SATURDAY_NOON) is True


def test_find_unusual_reasons_is_empty_for_a_normal_weekday_edit():
    assert find_unusual_reasons(KNOWN_ACTOR, {"action": "edit"}, WEDNESDAY_NOON) == []


def test_find_unusual_reasons_lists_every_matching_rule():
    actor = {"isUnusual": True, "actingAs": {"personName": "Laura Parker"}}

    assert find_unusual_reasons(actor, {"action": "remove"}, SATURDAY_NOON) == [
        "unknown_actor",
        "masquerading",
        "removal",
        "after_hours",
    ]


def test_reason_badges_labels_stored_reasons():
    assert reason_badges(["removal", "after_hours"], True) == [
        {"key": "removal", "label": "Removal"},
        {"key": "after_hours", "label": "After hours"},
    ]


def test_reason_badges_falls_back_to_a_plain_unusual_badge_for_older_rows():
    assert reason_badges([], True) == [{"key": "unusual", "label": "Unusual"}]
    assert reason_badges(None, False) == []
