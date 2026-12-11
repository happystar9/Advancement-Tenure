"""Daily reminders to FET members (F3, F6, F7) and the FET lead (L1, L6), plus the lead's
"response window closed" notification (L5). Each returns what falls on `today`."""

from datetime import timedelta

from app.lib.email.email_destinations import (
    FET_COMPREHENSIVE,
    FET_LETTER,
    FET_OBSERVATION,
    FET_OVERVIEW,
    FET_PACKET,
    fet_link,
)
from app.lib.email.email_queue import NOTIFICATION
from app.lib.email.email_words import make_email
from app.lib.email.reminder_schedule import (
    DUE_SOON,
    DUE_TODAY,
    HEADS_UP,
    OVERDUE,
    add_weekdays,
    friday_ladder,
    reminder_step,
    when_phrase,
)
from app.lib.email.reminders_review import reminder
from app.lib.email.review_context import candidate_name, fet_lead, format_date
from app.lib.js_values import as_date

LETTER_WEEK = 8


def observation_target(context, settings):
    """The observation target date: the chosen week's Friday, counted back from the letter's due date."""
    letter_due = context["due"]["letterDue"]

    if not letter_due:
        return None

    return letter_due - timedelta(weeks=LETTER_WEEK - settings["observation_week"])


def observation_due(context, today, settings):
    """F3: members who have not submitted a course observation. Stops when the letter is shared."""
    if context["review"]["lor_sent_at"]:
        return []

    target = observation_target(context, settings)
    step = reminder_step(today, target, friday_ladder(settings), settings["overdue_every"])

    if not step:
        return []

    candidate = candidate_name(context)
    subject = {
        HEADS_UP: f"Plan your course observation for {candidate}",
        OVERDUE: f"Course observation for {candidate} is past due",
    }.get(step, f"Course observation for {candidate} due {when_phrase(today, target)}" if target else "")
    detail = (
        f"We ask that your observations be completed by {format_date(target)}. The Course Observations, "
        "Comprehensive Review, and Letter of Recommendation must be completed and submitted to the Candidate, "
        f"Dean, and Chair by {context['dates']['letterDue']}."
    )

    return [
        reminder("F3", member, context, step, today, subject, [detail],
                 fet_link("Open course observations", member, context["reviewId"], FET_OBSERVATION))
        for member in context["fet"]
        if not member["observationsSubmitted"]
    ]


def _pending_items(member, progress):
    items = []

    if progress["letterUploadedAt"] and member["letterMark"] is None:
        items.append(("Agree to the letter of recommendation", as_date(progress["letterUploadedAt"])))

    if progress["comprehensiveSubmittedAt"] and member["formDMark"] is None:
        items.append(("Acknowledge the Comprehensive Review", as_date(progress["comprehensiveSubmittedAt"])))

    return items


def agreement_needed(context, progress, today, settings):
    """F6: members who have not agreed to the letter or acknowledged the Comprehensive Review."""
    if context["review"]["lor_sent_at"]:
        return []

    due = context["due"]["letterDue"]
    ladder = [(step, days) for step, days in friday_ladder(settings) if step in (DUE_SOON, DUE_TODAY)]
    candidate = candidate_name(context)
    emails = []

    for member in context["fet"]:
        items = _pending_items(member, progress)

        if not items:
            continue

        is_nudge_day = any(add_weekdays(started, settings["agreement_nudge"]) == today for _label, started in items)
        step = reminder_step(today, due, ladder, settings["overdue_every"]) or ("nudge" if is_nudge_day else None)

        if not step:
            continue

        subject = {
            "nudge": f"Waiting on you: FET letter for {candidate}",
            OVERDUE: f"The FET letter for {candidate} is past due",
        }.get(step, f"The FET letter for {candidate} is due {when_phrase(today, due)}" if due else "")
        pending = "Still waiting on you:\n" + "\n".join(f"- {label}" for label, _started in items)
        path = FET_LETTER if member["letterMark"] is None and progress["letterUploadedAt"] else FET_COMPREHENSIVE
        emails.append(reminder("F6", member, context, step, today, subject, [
            "Your FET lead is waiting on you before the letter can be shared.", pending,
        ], fet_link("Open the review", member, context["reviewId"], path)))

    return emails


def access_ending(context, today, settings):
    """F7: a member's access window ends before the packet goes to the Provost."""
    if context["review"]["at_forward"]:
        return []

    ladder = [(HEADS_UP, settings["access_first"]), (DUE_SOON, settings["access_second"])]
    emails = []

    for member in context["fet"]:
        ends = as_date(member["accessEndsAt"]) if member["accessEndsAt"] else None
        step = reminder_step(today, ends, ladder)

        if not step or not ends:
            continue

        subject = f"Your FET access ends {format_date(ends) if step == HEADS_UP else when_phrase(today, ends)}"
        emails.append(reminder("F7", member, context, step, today, subject, [
            f"Your access to the review for {candidate_name(context)} ends {format_date(ends)}. If your team still "
            "needs access, ask Academic Affairs to extend it. If your team does not still need access, you can "
            "safely ignore this email.",
        ], fet_link("Open the review", member, context["reviewId"], FET_OVERVIEW)))

    return emails


def _count(members, test):
    return f"{sum(1 for member in members if test(member))} of {len(members)}"


def letter_due(context, today, settings):
    """L1: the lead has not shared the letter yet."""
    lead = fet_lead(context)
    due = context["due"]["letterDue"]

    if not lead or context["review"]["lor_sent_at"]:
        return []

    step = reminder_step(today, due, friday_ladder(settings), settings["overdue_every"])

    if not step:
        return []

    candidate = candidate_name(context)
    members = context["fet"]
    subject = (
        f"The FET letter for {candidate} is past due" if step == OVERDUE
        else f"The FET letter for {candidate} is due {when_phrase(today, due)}"
    )
    status = (
        f"Where things stand for {candidate}:\n"
        f"- Observations submitted: {_count(members, lambda m: m['observationsSubmitted'])}\n"
        f"- Comprehensive Review acknowledged: {_count(members, lambda m: m['formDMark'] is not None)}\n"
        f"- Letter agreements: {_count(members, lambda m: m['letterMark'] is not None)}"
    )

    return [reminder("L1", lead, context, step, today, subject, [status],
                     fet_link("Open the letter", lead, context["reviewId"], FET_LETTER))]


def packet_due(context, progress, today, settings):
    """L6: the letter is shared and the lead has not sent the packet."""
    lead = fet_lead(context)
    review = context["review"]
    due = context["due"]["packetDue"]

    if not lead or not review["lor_sent_at"] or review["fet_forward"]:
        return []

    step = reminder_step(today, due, friday_ladder(settings), settings["overdue_every"],
                         opens_on=as_date(review["lor_sent_at"]))

    if not step:
        return []

    candidate = candidate_name(context)
    subject = (
        f"The FET packet for {candidate} is past due" if step == OVERDUE
        else f"The FET packet for {candidate} is due {when_phrase(today, due)}"
    )

    return [reminder("L6", lead, context, step, today, subject, [
        f"The final packet for {candidate} is due {context['dates']['packetDue']}. "
        f"Responses received: {min(len(progress['responderIds']), 3)} of 3.",
    ], fet_link("Open the packet", lead, context["reviewId"], FET_PACKET))]


def response_window_closed(context, progress, today):
    """L5, second version: the first weekday after the response date, when not every response came in."""
    lead = fet_lead(context)
    review = context["review"]
    due = context["due"]["responseDue"]

    if not lead or not due or not review["lor_sent_at"] or review["fet_forward"] or len(progress["responderIds"]) >= 3:
        return []

    if add_weekdays(due, 1) != today:
        return []

    candidate = candidate_name(context)
    subject = f"The packet for {candidate} is ready to send"

    return [make_email(
        "L5", NOTIFICATION, lead, f"L5:review:{context['reviewId']}:window-closed:{due.isoformat()}", subject,
        [
            f"The response window for {candidate} closed on {context['dates']['responseDue']}. Responses received: "
            f"{len(progress['responderIds'])} of 3. If the team needs to revise the letter or add an addendum, "
            f"do that first. Then send the packet to the A&T committee by {context['dates']['packetDue']}.",
        ],
        fet_link("Send the packet", lead, context["reviewId"], FET_PACKET),
        subject + ".",
        context["reviewId"],
    )]
