"""C10: once a year, on the date Academic Affairs picks, tells faculty who can apply for
advancement and have not opted in. It is not sent until both of its dates are set."""

from datetime import date

from app.lib.email.email_destinations import CANDIDATE_DASHBOARD, candidate_link
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email
from app.lib.email.reminder_schedule import to_weekday
from app.lib.email.review_context import format_date
from app.lib.people.tenure_status import is_reviewed_faculty
from app.repositories.people.advancement_preference_repository import find_advancement_preference
from app.repositories.people.faculty_repository import find_all_faculty

ELIGIBLE = "eligible"


def _in_year(year, month_day):
    """That month and day in `year`; February 29 becomes the 28th in other years."""
    month, day = month_day

    try:
        return date(year, month, day)
    except ValueError:
        return date(year, month, day - 1)


def is_send_day(today, settings):
    send_on = settings["advancement_email_date"]

    if not send_on or not settings["advancement_optin_date"]:
        return False

    return to_weekday(_in_year(today.year, send_on)) == today


def apply_by(today, settings):
    """The next opt-in deadline on or after today."""
    deadline = _in_year(today.year, settings["advancement_optin_date"])

    return deadline if deadline >= today else _in_year(today.year + 1, settings["advancement_optin_date"])


def eligibility_emails(people_with_preferences, today, settings):
    deadline = format_date(apply_by(today, settings))
    subject = "You may be eligible to apply for advancement"

    return [
        make_email(
            "C10", NOTIFICATION, person, f"C10:{today.year}", subject,
            [
                "Based on your time in rank, you may be eligible to apply for advancement to "
                f"{preference.get('targetRankLabel') or 'the next rank'}. Advancement is optional.",
                'If you want to apply, let Academic Affairs know by clicking "Apply for Advancement" on your '
                f"dashboard. You would need to apply by {deadline}.",
            ],
            candidate_link("See your dashboard", CANDIDATE_DASHBOARD),
            subject + ".",
        )
        for person, preference in people_with_preferences
        if preference and preference.get("status") == ELIGIBLE and preference.get("wantsAdvancement") is not True
    ]


async def advancement_emails(today, settings):
    if not is_send_day(today, settings):
        return []

    people = [person for person in await find_all_faculty() if is_reviewed_faculty(person)]
    pairs = [(person, await find_advancement_preference(person["id"])) for person in people]

    return eligibility_emails(pairs, today, settings)
