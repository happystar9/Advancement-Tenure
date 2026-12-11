"""Loads one review with its people and due dates, in the shape the email builders use."""

from app.lib.audit.request_actor import to_person_name
from app.lib.email.email_words import review_type_label
from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.js_values import as_date
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.email.review_people_repository import find_review_people

DUE_KEYS = ("dossierDue", "letterDue", "responseDue", "packetDue")
NO_DATE = "the date shown in Faculty Reviews"


def format_date(value):
    """'Friday, January 15, 2027', or a fallback when there is no date."""
    day = as_date(value) if value else None

    if not day:
        return NO_DATE

    return f"{day:%A}, {day:%B} {day.day}, {day.year}"


def candidate_name(context):
    return to_person_name(context["candidate"])


def fet_lead(context):
    return next((member for member in context["fet"] if member["isLead"]), None)


async def load_review_context(review_id, client=None):
    """The review's people, type label, and formatted due dates, or None."""
    people = await find_review_people(review_id, client)

    if not people or not people["candidate"]:
        return None

    semesters = await load_academic_semesters(client)
    deadlines = review_deadlines(people["review"], semesters)

    return {
        **people,
        "reviewId": review_id,
        "reviewType": review_type_label(people["review"]["review_type"]),
        "dates": {key: format_date(deadlines.get(key)) for key in DUE_KEYS},
        "due": {key: as_date(deadlines[key]) if deadlines.get(key) else None for key in DUE_KEYS},
        "semesters": semesters,
    }
