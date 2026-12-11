from datetime import date, datetime, timezone

from app.lib.email.email_schedule import summary_run_date

SEVEN = (7, 0)


def utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


def test_summary_is_due_from_the_send_time_on_weekdays():
    # Monday, March 15, 2027. Mountain time is UTC-6 in March after daylight saving starts.
    assert summary_run_date(utc(2027, 3, 15, 12, 59), SEVEN) is None
    assert summary_run_date(utc(2027, 3, 15, 13, 0), SEVEN) == date(2027, 3, 15)
    assert summary_run_date(utc(2027, 3, 15, 22, 0), SEVEN) == date(2027, 3, 15)


def test_summary_uses_the_mountain_date_late_in_the_evening():
    # 11 PM Monday in Denver is already Tuesday in UTC.
    assert summary_run_date(utc(2027, 3, 16, 5, 0), SEVEN) == date(2027, 3, 15)


def test_no_summary_on_weekends():
    assert summary_run_date(utc(2027, 3, 13, 18, 0), SEVEN) is None
    assert summary_run_date(utc(2027, 3, 14, 18, 0), SEVEN) is None
