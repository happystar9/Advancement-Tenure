from datetime import date

from app.lib.email.email_settings import effective_settings
from app.lib.email.reminder_schedule import (
    add_weekdays,
    friday_ladder,
    next_monday_after,
    reminder_step,
    to_weekday,
    when_phrase,
)

LADDER = friday_ladder(effective_settings({}))
DUE = date(2027, 3, 12)


def test_default_steps_for_a_friday_deadline():
    steps = {day: reminder_step(day, DUE, LADDER, 7) for day in [
        date(2027, 2, 26), date(2027, 3, 5), date(2027, 3, 10), date(2027, 3, 11),
        date(2027, 3, 12), date(2027, 3, 15), date(2027, 3, 16), date(2027, 3, 22),
    ]}

    assert steps == {
        date(2027, 2, 26): "heads-up",
        date(2027, 3, 5): "coming-up",
        date(2027, 3, 10): "due-soon",
        date(2027, 3, 11): None,
        date(2027, 3, 12): "due-today",
        date(2027, 3, 15): "overdue",
        date(2027, 3, 16): None,
        date(2027, 3, 22): "overdue",
    }


def test_no_overdue_reminders_unless_asked_for():
    assert reminder_step(date(2027, 3, 15), DUE, LADDER) is None


def test_steps_before_the_task_opens_are_skipped():
    opens = date(2027, 3, 6)

    assert reminder_step(date(2027, 3, 5), DUE, LADDER, opens_on=opens) is None
    assert reminder_step(date(2027, 3, 10), DUE, LADDER, opens_on=opens) == "due-soon"


def test_weekend_steps_move_to_the_friday_before():
    assert to_weekday(date(2027, 3, 13)) == date(2027, 3, 12)
    assert reminder_step(date(2027, 3, 12), date(2027, 3, 15), [("due-soon", 2)]) == "due-soon"


def test_a_list_of_days_sends_the_step_on_each():
    ladder = [("heads-up", [60, 30])]

    assert reminder_step(date(2027, 2, 10), DUE, ladder) == "heads-up"
    assert reminder_step(date(2027, 1, 11), DUE, ladder) == "heads-up"


def test_calendar_helpers():
    assert next_monday_after(DUE) == date(2027, 3, 15)
    assert next_monday_after(date(2027, 3, 15)) == date(2027, 3, 22)
    assert add_weekdays(DUE, 2) == date(2027, 3, 16)


def test_when_phrase_reads_naturally():
    assert when_phrase(DUE, DUE) == "today"
    assert when_phrase(date(2027, 3, 11), DUE) == "tomorrow"
    assert when_phrase(date(2027, 3, 10), DUE) == "this Friday"
    assert when_phrase(date(2027, 3, 5), DUE) == "next Friday"
    assert when_phrase(date(2027, 2, 26), DUE) == "in two weeks"
    assert when_phrase(date(2027, 3, 2), DUE) == "in 10 days"
