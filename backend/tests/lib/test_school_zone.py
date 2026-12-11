from datetime import datetime, timezone

from app.lib.audit.audit_labels import AUDIT_ZONE
from app.lib import school_zone
from app.lib.school_zone import SCHOOL_ZONE


def test_school_zone_is_mountain_time():
    assert SCHOOL_ZONE.key == "America/Denver"
    assert AUDIT_ZONE is SCHOOL_ZONE


def test_school_today_reads_the_date_in_mountain_time(monkeypatch):
    class LateUtcEvening(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 3, 3, 0, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(school_zone, "datetime", LateUtcEvening)

    assert school_zone.school_today().isoformat() == "2026-12-02"
