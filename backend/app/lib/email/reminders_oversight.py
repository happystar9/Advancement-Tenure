"""Reminders for the people who oversee reviews: the dean and Academic Affairs when a dossier,
letter or packet falls behind (E1, E2), Academic Affairs' Monday lists (A2, A4), and the
Provost and President while a packet waits on their choice (O4)."""

from app.lib.audit.request_actor import to_person_name
from app.lib.email.email_destinations import (
    ADMIN_DOSSIERS,
    ADMIN_FET_PROGRESS,
    ADMIN_ROLE,
    DEAN_ROLE,
    ROLE_HOME,
    faculty_progress,
    link,
    team_progress,
)
from app.lib.email.email_queue import REMINDER
from app.lib.email.email_words import make_email, person_with_department
from app.lib.email.reminder_schedule import (
    DUE_SOON,
    DUE_TODAY,
    OVERDUE,
    is_repeat_day,
    next_monday_after,
    reminder_step,
    when_phrase,
)
from app.lib.email.reminders_review import interim_tenure_note, is_dossier_open, reminder
from app.lib.email.review_context import candidate_name, fet_lead
from app.lib.js_values import as_date

MONDAY = 0
DEAN_AREA = " in your division"


def _steps(today, due, settings):
    """(dean step, admin step): the dean hears from the early warning, Academic Affairs from the due date."""
    dean = reminder_step(today, due, [(DUE_SOON, settings["dean_warning"]), (DUE_TODAY, 0)], settings["overdue_every"])
    admin = reminder_step(today, due, [(DUE_TODAY, 0)], settings["overdue_every"])

    return dean, admin


def _when(step, date):
    return f"was due {date}" if step == OVERDUE else ("is due today" if step == DUE_TODAY else f"is due {date}")


def dossier_behind(context, today, settings, admins):
    """E1: the candidate's dossier is not submitted. Chairs are not told."""
    if not is_dossier_open(context):
        return []

    due = context["due"]["dossierDue"]
    candidate = person_with_department(context["candidate"])
    date = context["dates"]["dossierDue"]
    emails = []

    dean_step, admin_step = _steps(today, due, settings)
    groups = [
        (dean_step, context["deans"], DEAN_AREA, link("See the review", DEAN_ROLE, faculty_progress(context["candidate"]["id"]))),
        (admin_step, admins, "", link("See the review", ADMIN_ROLE, team_progress(context["reviewId"]))),
    ]

    for step, people, area, action in groups:
        if not step:
            continue

        subject = {
            OVERDUE: f"A dossier{area} is past due",
            DUE_TODAY: f"A dossier{area} is due today and not submitted",
        }.get(step, f"A dossier{area} is due {when_phrase(today, due)} and not submitted" if due else "")
        detail = [
            f"{candidate} has not submitted their dossier for their {context['reviewType']} review. "
            f"It {_when(step, date)}.",
            f"Please check in with them. {interim_tenure_note(context)}".strip(),
        ]
        emails += [reminder("E1", person, context, step, today, subject, detail, action) for person in people]

    return emails


def _fet_step(context, progress):
    """(step name, due key, status line) for the FET step that is open, or None."""
    review = context["review"]
    members = context["fet"]

    if not review["lor_sent_at"]:
        done = sum(1 for member in members if member["observationsSubmitted"])
        return "FET letter", "letterDue", f"Observations submitted: {done} of {len(members)}"

    if not review["fet_forward"]:
        return "final packet", "packetDue", f"Responses received: {min(len(progress['responderIds']), 3)} of 3"

    return None


def fet_behind(context, progress, today, settings, admins):
    """E2: the FET letter or final packet is not done."""
    open_step = _fet_step(context, progress)

    if not open_step:
        return []

    step_name, due_key, status = open_step
    due = context["due"][due_key]
    candidate = candidate_name(context)
    lead = fet_lead(context)
    emails = []

    dean_step, admin_step = _steps(today, due, settings)
    groups = [
        (dean_step, context["deans"], DEAN_AREA, link("See the FET", DEAN_ROLE, team_progress(context["reviewId"]))),
        (admin_step, admins, "", link("See the FET", ADMIN_ROLE, team_progress(context["reviewId"]))),
    ]

    for step, people, area, action in groups:
        if not step:
            continue

        subject = {
            OVERDUE: f"An FET{area} is behind schedule",
            DUE_TODAY: f"An FET{area} is due today and not finished",
        }.get(step, f"An FET{area} is due {when_phrase(today, due)} and not finished" if due else "")
        detail = [
            f"The {step_name} for {candidate} {_when(step, context['dates'][due_key])} and is not done yet.",
            f"FET lead: {to_person_name(lead) if lead else 'none assigned'}\n{status}",
        ]
        emails += [reminder("E2", person, context, step, today, subject, detail, action) for person in people]

    return emails


def _month_day(value):
    day = as_date(value)

    return f"{day:%B} {day.day}" if day else "recently"


def _weekly(code, person, today, subject, paragraphs, action):
    return make_email(code, REMINDER, person, f"{code}:{today.isoformat()}", subject, paragraphs, action, subject)


def dossiers_waiting(contexts, today, admins):
    """A2: every Monday, the dossiers waiting for Academic Affairs approval."""
    waiting = [c for c in contexts if c["review"]["aa_status"] == "pending" and c["review"]["submitted_at"]]

    if today.weekday() != MONDAY or not waiting:
        return []

    lines = "\n".join(
        f"- {person_with_department(c['candidate'])}, submitted {_month_day(c['review']['submitted_at'])}"
        for c in waiting
    )
    subject = f"{len(waiting)} {'dossier is' if len(waiting) == 1 else 'dossiers are'} waiting for approval"

    return [_weekly("A2", admin, today, subject, [
        "These dossiers are waiting for your approval. Their FETs cannot start until you approve them:", lines,
    ], link("Review dossiers", ADMIN_ROLE, ADMIN_DOSSIERS)) for admin in admins]


def overdue_steps(context, progress, today):
    """Every overdue step of one review, as lines for the Monday list."""
    review = context["review"]
    due = context["due"]
    dates = context["dates"]
    name = candidate_name(context)
    lines = []

    if is_dossier_open(context) and due["dossierDue"] and due["dossierDue"] < today:
        lines.append(f"{name}: dossier was due {dates['dossierDue']}")

    if not review["lor_sent_at"] and due["letterDue"] and due["letterDue"] < today:
        lines.append(f"{name}: FET letter was due {dates['letterDue']}")

    if review["lor_sent_at"] and not review["fet_forward"]:
        if due["responseDue"] and due["responseDue"] < today and len(progress["responderIds"]) < 3:
            lines.append(f"{name}: responses were due {dates['responseDue']}")

        if due["packetDue"] and due["packetDue"] < today:
            lines.append(f"{name}: final packet was due {dates['packetDue']}")

    return [(context["review"]["division"] or "", line) for line in lines]


def overdue_summary(division_lines, review_count, today, admins):
    """A4: every Monday, one list of everything overdue, grouped by division."""
    if today.weekday() != MONDAY or not division_lines:
        return []

    text = "\n".join(f"- {division + ': ' if division else ''}{line}" for division, line in sorted(division_lines))
    subject = f"Overdue this week: {len(division_lines)} {'step' if len(division_lines) == 1 else 'steps'}"

    return [_weekly("A4", admin, today, subject, [
        f"{len(division_lines)} overdue across {review_count} {'review' if review_count == 1 else 'reviews'}:", text,
    ], link("Open FET progress", ADMIN_ROLE, ADMIN_FET_PROGRESS)) for admin in admins]


def _waiting_since(review, role):
    if not review["at_forward"]:
        return None

    if role == "provost":
        return review["at_changed_at"] if review["provost_forward"] is None else None

    if review["pres_approve"] is not None:
        return None

    return max(filter(None, [review["at_changed_at"], review["provost_changed_at"]]), default=None)


def decisions_needed(contexts, today, settings, people_by_role):
    """O4: the Provost and President hear weekly while a packet waits on their choice."""
    emails = []

    for role, people in people_by_role.items():
        waiting = [
            c for c in contexts
            if (since := _waiting_since(c["review"], role))
            and is_repeat_day(today, next_monday_after(as_date(since)), settings["decision_every"])
        ]

        if not waiting:
            continue

        lines = "\n".join(f"- {candidate_name(c)}, {c['reviewType']}" for c in waiting)
        subject = f"Your decision is needed on {len(waiting)} {'packet' if len(waiting) == 1 else 'packets'}"
        emails += [_weekly("O4", person, today, subject, [
            "These packets are waiting for you to choose Recommend or Do not recommend:", lines,
        ], link("Open your packets", role, ROLE_HOME)) for person in people]

    return emails
