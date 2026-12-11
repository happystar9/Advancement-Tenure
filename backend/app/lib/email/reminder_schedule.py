"""Which reminder step, if any, falls on a given day. Steps count back from a due date; a
step that lands on a weekend moves to the Friday before; overdue reminders start the Monday
after the due date and repeat every so many days. Nothing here touches the database."""

from datetime import timedelta

HEADS_UP = "heads-up"
COMING_UP = "coming-up"
DUE_SOON = "due-soon"
DUE_TODAY = "due-today"
OVERDUE = "overdue"
MONDAY = 0
FRIDAY = 4
WEEK_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}


def to_weekday(day):
    """The same day, or the Friday before when it falls on a weekend."""
    if day.weekday() > FRIDAY:
        return day - timedelta(days=day.weekday() - FRIDAY)

    return day


def next_monday_after(day):
    return day + timedelta(days=(MONDAY - day.weekday()) % 7 or 7)


def add_weekdays(day, count):
    current = day

    while count > 0:
        current += timedelta(days=1)

        if current.weekday() <= FRIDAY:
            count -= 1

    return current


def is_repeat_day(today, first, every):
    """True on `first` and every `every` days after it."""
    return today >= first and (today - first).days % max(every, 1) == 0


def friday_ladder(settings):
    """The steps for a Friday deadline, from the settings."""
    return [
        (HEADS_UP, settings["fri_heads_up"]),
        (COMING_UP, settings["fri_coming_up"]),
        (DUE_SOON, settings["fri_due_soon"]),
        (DUE_TODAY, 0),
    ]


def reminder_step(today, due, ladder, overdue_every=None, opens_on=None):
    """The step that falls on `today`, or None. `ladder` is [(step, days before)]; a list of
    days sends that step on each. Steps before `opens_on` are skipped. Overdue reminders
    are sent only when `overdue_every` is given."""
    if due is None:
        return None

    for step, days in ladder:
        for count in days if isinstance(days, list) else [days]:
            day = to_weekday(due - timedelta(days=count))

            if day == today and (opens_on is None or day >= opens_on):
                return step

    if overdue_every and today > due and is_repeat_day(today, next_monday_after(due), overdue_every):
        return OVERDUE

    return None


def when_phrase(today, due):
    """How far off a due date is, in words: 'today', 'this Friday', 'next Friday', 'in two weeks'."""
    days = (due - today).days
    weekday = f"{due:%A}"

    if days == 0:
        return "today"

    if days == 1:
        return "tomorrow"

    if 1 < days < 7 and due.weekday() > today.weekday():
        return f"this {weekday}"

    if days <= 7:
        return f"next {weekday}"

    if days % 7 == 0 and days // 7 in WEEK_WORDS:
        return f"in {WEEK_WORDS[days // 7]} weeks"

    return f"in {days} days"
