from datetime import date, timedelta

from app.lib.js_values import as_date


# Hires after this month started too far into fall for it to count.
LAST_FALL_HIRE_MONTH = 9
ACADEMIC_YEAR_START_MONTH = 8
FRIDAY = 4


def academic_year_start(year, month):
    """The calendar year whose August opens the academic year that holds this month."""
    return year if month >= ACADEMIC_YEAR_START_MONTH else year - 1


def academic_year_text(start):
    """2026 -> "2026–27"."""
    return f"{start}–{str(start + 1)[-2:]}"


def term_calendar_year(academic_year, term):
    """The calendar year a term is held in; an academic year is named for its fall."""
    return academic_year if term == "fall" else academic_year + 1


def term_academic_year(year, term):
    return year if term == "fall" else year - 1


def term_label(year, term):
    name = "Spring" if term == "spring" else "Fall"

    return f"{name} {year}"


def previous_semester(year, term):
    """The semester before (calendar_year, term); only fall and spring count."""
    if term == "fall":
        return year, "spring"

    return year - 1, "fall"


def semester_week_friday(starts_on, week):
    """The Friday of the nth week of a semester that starts on `starts_on`."""
    return starts_on + timedelta(days=(FRIDAY - starts_on.weekday()) % 7 + (week - 1) * 7)


def first_semester(start):
    """The review clock always starts in a fall: the hire year's fall for January to September hires,
    the next fall for October to December hires."""
    if start.month > LAST_FALL_HIRE_MONTH:
        return start.year + 1, "fall"

    return start.year, "fall"


def semesters_from(start):
    year, term = first_semester(start)

    for _ in range(80):
        yield year, term

        if term == "spring":
            term = "fall"
        else:
            year += 1
            term = "spring"


# Used only for years Banner has not published yet.
FALLBACK_DATES = {
    "fall": ((8, 18), (12, 15)),
    "spring": ((1, 10), (5, 15)),
}


def semester_dates(semesters, year, term):
    """(starts_on, ends_on) for the term held in calendar year `year`: Banner's dates, else the fallback."""
    academic_year = term_academic_year(year, term)

    for item in semesters or []:
        if item.get("academic_year") == academic_year and item.get("term") == term:
            starts_on = as_date(item.get("starts_on"))
            ends_on = as_date(item.get("ends_on"))

            if starts_on and ends_on:
                return starts_on, ends_on

    (start_month, start_day), (end_month, end_day) = FALLBACK_DATES[term]

    return date(year, start_month, start_day), date(year, end_month, end_day)


def fall_starts_on(semesters, year):
    return semester_dates(semesters, year, "fall")[0]
