"""Advancement on the admin's Faculty needing a FET list.

Advancement only becomes a FET review once the faculty member opts in, so the list also shows
everyone eligible who has not opted in: "Needs to opt in" (to be reminded) or "Not applying".
Each row of an eligible person is tagged with their choice, so a Tenure or Interim row shows
when Advancement could be combined with it.
"""

from datetime import datetime, timezone

from app.lib.table.due_fet_rows import due_fet_row
from app.lib.table.needs_fet_years import NEEDS_FET_STATUS, UPCOMING_STATUS
from app.lib.table.review_eligibility import advancement_starts_on
from app.lib.table.table_format import academic_year_from_date

OPTED_IN = "Opted in"
NEEDS_OPT_IN = "Needs to opt in"
NOT_APPLYING = "Not applying"

ADVANCEMENT_TYPES = {"advancement", "advancement_+_tenure", "advancement_+_interim"}

NEXT_STEPS = {
    OPTED_IN: "Create an evaluation team.",
    NEEDS_OPT_IN: "Remind them to opt in or decline advancement.",
    NOT_APPLYING: "Nothing unless they opt in.",
}


def advancement_choice(wants_advancement):
    if wants_advancement is True:
        return OPTED_IN

    if wants_advancement is False:
        return NOT_APPLYING

    return NEEDS_OPT_IN


def advancement_year(person, semesters=None):
    """(academic year text, starts_on) the person becomes eligible for advancement, or None."""
    starts_on = advancement_starts_on(person, semesters)

    if starts_on is None:
        return None

    return academic_year_from_date(starts_on), starts_on


def _advancement_years_by_faculty(reviews):
    years = {}

    for review in reviews:
        if (review.get("reviewType") or review.get("type")) in ADVANCEMENT_TYPES:
            year = academic_year_from_date(review.get("dateStarted"))
            years.setdefault(str(review.get("facultyId")), []).append(year)

    return years


def _advancement_row(person, year, starts_on, today):
    choice = advancement_choice(person.get("wantsAdvancement"))
    is_opted_in = choice == OPTED_IN
    is_started = starts_on <= today
    status = (NEEDS_FET_STATUS if is_started else UPCOMING_STATUS) if is_opted_in else choice

    return {
        **due_fet_row(person, "advancement", year),
        "id": f"due-{person.get('id')}-advancement",
        "status": status,
        "fetStatus": status,
        "currentStep": f"Eligible for advancement from {starts_on.isoformat()}.",
        "nextStep": NEXT_STEPS[choice],
        "advancement": choice,
        "isAwaitingOptIn": not is_opted_in,
        "isNeedsAction": is_opted_in and is_started,
    }


def advancement_projected_rows(faculty, reviews, semesters=None, today=None):
    """One row per person in the academic year they become eligible for advancement, unless
    they have had an advancement review that year or later."""
    current = (today or datetime.now(timezone.utc)).date()
    had = _advancement_years_by_faculty(reviews)
    rows = []

    for person in faculty:
        eligible = advancement_year(person, semesters)

        if eligible is None:
            continue

        year, starts_on = eligible

        if any(started and started >= year for started in had.get(str(person.get("id")), [])):
            continue

        rows.append(_advancement_row(person, year, starts_on, current))

    return rows


def current_advancement_rows(rows, projected, open_faculty_ids, today=None):
    """Advancement rows for the Current list: eligible by the end of this academic year, not in a
    current FET review, and not already listed (that row is tagged instead)."""
    current_year = academic_year_from_date(today or datetime.now(timezone.utc))
    listed = {row.get("facultyId") for row in rows}

    return [
        row for row in projected
        if row.get("year") <= current_year
        and row.get("facultyId") not in listed
        and row.get("facultyId") not in open_faculty_ids
    ]


def year_advancement_rows(rows, projected, year):
    """Advancement rows for a picked year: people who become eligible that year and are not
    already listed in it (that row is tagged instead)."""
    listed = {row.get("facultyId") for row in rows}

    return [row for row in projected if row.get("year") == year and row.get("facultyId") not in listed]


def _tagged(row, eligible):
    if row.get("advancement"):
        return row

    if "advancement" in str(row.get("reviewType") or "").lower():
        return {**row, "advancement": OPTED_IN}

    if eligible and row.get("year") and eligible[0] <= row.get("year"):
        return {**row, "advancement": eligible[1]}

    return row


def with_advancement_tags(rows, faculty, semesters=None):
    """Tag each row whose person is eligible for advancement by that row's year with their choice."""
    eligible_by_faculty = {}

    for person in faculty:
        eligible = advancement_year(person, semesters)

        if eligible is not None:
            choice = advancement_choice(person.get("wantsAdvancement"))
            eligible_by_faculty[str(person.get("id"))] = (eligible[0], choice)

    return [_tagged(row, eligible_by_faculty.get(row.get("facultyId"))) for row in rows]
