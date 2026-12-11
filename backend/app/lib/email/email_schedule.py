"""When the daily summary goes out: once each weekday, at the summary time in Mountain time."""

from app.lib.school_zone import SCHOOL_ZONE

SUMMARY_ZONE = SCHOOL_ZONE
SATURDAY = 5


def summary_run_date(now, summary_time):
    """Today's date in Mountain time when the summary is due now, or None. A run that is
    late because the backend was down still happens later the same day."""
    local = now.astimezone(SUMMARY_ZONE)

    if local.weekday() >= SATURDAY:
        return None

    hour, minute = summary_time
    slot = local.replace(hour=hour, minute=minute, second=0, microsecond=0)

    return local.date() if local >= slot else None
