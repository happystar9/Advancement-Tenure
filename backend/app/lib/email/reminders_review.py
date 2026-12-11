"""Daily reminders to the candidate (C2, C6) and to the chair and dean (CD3). Each takes a
review context, the review's progress, today's date and the email settings, and returns the
reminders that fall today. Reminders only ever go in the daily summary."""

from app.lib.email.chair_dean_emails import chairs_and_deans
from app.lib.email.email_destinations import (
    CANDIDATE_DOSSIER,
    CANDIDATE_LETTER,
    OFFICE_LETTERS,
    candidate_link,
    office_link,
)
from app.lib.email.email_queue import REMINDER
from app.lib.email.email_words import make_email
from app.lib.email.reminder_schedule import (
    COMING_UP,
    DUE_SOON,
    DUE_TODAY,
    OVERDUE,
    friday_ladder,
    reminder_step,
    when_phrase,
)
from app.lib.email.review_context import candidate_name
from app.lib.js_values import as_date

INTERIM_TENURE_TYPES = {"interim", "tenure", "advancement_+_tenure", "advancement_+_interim"}
RESPONSE_LADDER_STEPS = (COMING_UP, DUE_SOON, DUE_TODAY)


def reminder(code, person, context, step, today, subject, paragraphs, action):
    """One reminder. The key includes today, so a repeating overdue reminder is new each time."""
    return make_email(
        code, REMINDER, person, f"{code}:review:{context['reviewId']}:{step}:{today.isoformat()}",
        subject, paragraphs, action, subject, context["reviewId"],
    )


def interim_tenure_note(context):
    is_required = context["review"]["review_type"] in INTERIM_TENURE_TYPES

    return "Interim and tenure reviews cannot be skipped." if is_required else ""


def is_dossier_open(context):
    review = context["review"]

    return not review["submitted_at"] and review["aa_status"] != "approved"


def dossier_due(context, today, settings):
    """C2: the candidate's dossier is not submitted yet."""
    due = context["due"]["dossierDue"]

    if not is_dossier_open(context):
        return []

    step = reminder_step(today, due, friday_ladder(settings), settings["overdue_every"])

    if not step:
        return []

    date = context["dates"]["dossierDue"]

    if step == OVERDUE:
        subject = "Your dossier is past due"
        opener = (
            f"Your dossier was due {date} and has not been submitted. Your FET cannot start until it is. "
            f"{interim_tenure_note(context)} Submit it as soon as you can, or contact Academic Affairs."
        ).replace("  ", " ")
    else:
        subject = f"Your dossier is due {when_phrase(today, due)}"
        opener = f"Your dossier for your {context['reviewType']} review is due {date}."

    return [reminder("C2", context["candidate"], context, step, today, subject, [
        opener,
        "Submit your dossier when you have finished uploading all desired files.",
        "If you have any questions, concerns, or deadline adjustments, please contact your Division Dean "
        "or Academic Affairs.",
    ], candidate_link("Open your dossier", CANDIDATE_DOSSIER))]


def _response_ladder(settings):
    return [(step, days) for step, days in friday_ladder(settings) if step in RESPONSE_LADDER_STEPS]


def candidate_response_due(context, progress, today, settings):
    """C6: the letter was shared and the candidate has not responded. No overdue step:
    after the due date the packet can move on without it."""
    review = context["review"]
    due = context["due"]["responseDue"]

    if not review["lor_sent_at"] or review["fet_forward"] or context["candidate"]["id"] in progress["responderIds"]:
        return []

    step = reminder_step(today, due, _response_ladder(settings), opens_on=as_date(review["lor_sent_at"]))

    if not step:
        return []

    date = context["dates"]["responseDue"]
    opener = (
        "Today is the last day to respond to your FET letter." if step == DUE_TODAY
        else f"Your response to your FET letter is due {date}."
    )

    return [reminder("C6", context["candidate"], context, step, today,
                     f"Your FET letter response is due {when_phrase(today, due)}",
                     [opener, "Please write or finish your response."],
                     candidate_link("Write your response", CANDIDATE_LETTER))]


def chair_dean_response_due(context, progress, today, settings):
    """CD3: the chair or dean has not responded. Overdue reminders go until the FET sends
    the packet to the A&T committee."""
    review = context["review"]
    due = context["due"]["responseDue"]

    if not review["lor_sent_at"] or review["fet_forward"]:
        return []

    step = reminder_step(today, due, _response_ladder(settings), settings["overdue_every"],
                         opens_on=as_date(review["lor_sent_at"]))

    if not step:
        return []

    candidate = candidate_name(context)
    date = context["dates"]["responseDue"]
    emails = []

    for person, title, _area in chairs_and_deans(context):
        if person["id"] in progress["responderIds"]:
            continue

        if step == OVERDUE:
            subject, opener = f"Your response for {candidate} is overdue", "Your response to the FET letter is overdue."
        elif step == DUE_TODAY:
            subject = f"Your response for {candidate} is due today"
            opener = f"Your response to the FET letter for {candidate} is due today."
        else:
            subject = f"Your response for {candidate} is due {when_phrase(today, due)}"
            opener = f"Your response to the FET letter for {candidate} is due {date}."

        emails.append(reminder("CD3", person, context, step, today, subject, [opener],
                               office_link("Write your response", title, OFFICE_LETTERS)))

    return emails
