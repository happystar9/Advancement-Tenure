"""The school's local time zone, Mountain time, for dates and times people see."""

from datetime import datetime
from zoneinfo import ZoneInfo

SCHOOL_ZONE = ZoneInfo("America/Denver")


def school_today():
    """Today's date at the school, not on the server's clock."""
    return datetime.now(SCHOOL_ZONE).date()
