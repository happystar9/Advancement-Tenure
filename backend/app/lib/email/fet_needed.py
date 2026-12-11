"""DE1: tells each division dean about faculty who need an FET, counting back from when their
dossier is due. Uses the same calculations as the "Faculty needing a FET" list."""

from app.lib.people.names import full_name
from app.lib.email.email_destinations import DEAN_ROLE, link
from app.lib.email.email_queue import REMINDER
from app.lib.email.email_words import make_email, review_type_label
from app.lib.email.reminder_schedule import COMING_UP, DUE_SOON, HEADS_UP, OVERDUE, reminder_step, when_phrase
from app.lib.email.review_context import format_date
from app.lib.fet_forms.review_deadlines import friday_of_week, review_deadlines
from app.lib.js_values import as_date
from app.lib.people.tenure_status import is_reviewed_faculty
from app.lib.review_types import FET_REVIEW_TYPES
from app.lib.table.due_fet_rows import due_fet_rows
from app.lib.table.final_decision import has_final_decision
from app.lib.table.needs_fet_years import projected_rows
from app.lib.table.table_status import needs_fet_team
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.people.faculty_repository import faculty_eligibility, find_all_faculty
from app.repositories.table.review_repository import find_all_reviews

DOSSIER_WEEK = 2
NEEDS_FET_PATH = "/home?view=needs-fet"
MONDAY = 0
TEAM_RULE = (
    "Each FET needs at least three faculty: at least one from the department or division, at least one "
    "from outside the division, and a tenured lead."
)


def _entry(faculty_id, first, last, department, division, review_type, due):
    return {
        "facultyId": str(faculty_id),
        "name": full_name(first, last, "Unknown"),
        "department": department or "",
        "division": division or "",
        "reviewType": review_type_label(review_type),
        "due": due,
    }


def fet_needed_entries(reviews, projected, due_now, semesters):
    """Everyone who needs an FET, once each, with their dossier due date when there is one."""
    entries = {}

    for review in reviews:
        is_open = not has_final_decision(review, semesters)

        if review.get("reviewType") in FET_REVIEW_TYPES and needs_fet_team(review) and is_open:
            due = as_date(review_deadlines(review, semesters).get("dossierDue") or "")
            entries[str(review["facultyId"])] = _entry(
                review["facultyId"], review.get("firstName"), review.get("lastName"),
                review.get("department"), review.get("division"), review.get("reviewType"), due,
            )

    for row in projected:
        due = as_date(friday_of_week({"starts_on": row["startsOn"]}, DOSSIER_WEEK) or "")
        entries.setdefault(row["facultyId"], {**_row_entry(row), "due": due})

    for row in due_now:
        entries.setdefault(row["facultyId"], {**_row_entry(row), "due": None})

    return list(entries.values())


def _row_entry(row):
    return {
        "facultyId": row["facultyId"],
        "name": row["name"],
        "department": row["department"] if row["department"] != "—" else "",
        "division": row["division"] if row["division"] != "—" else "",
        "reviewType": str(row.get("reviewType") or "").lower(),
    }


def _step(entry, today, settings):
    """The step for one person today. Without a due date they are needed now: a Monday reminder."""
    if entry["due"] is None:
        return OVERDUE if today.weekday() == MONDAY else None

    ladder = [(HEADS_UP, settings["fet_heads_up"]), (COMING_UP, settings["fet_coming_up"]), (DUE_SOON, settings["fet_due_soon"])]

    return reminder_step(today, entry["due"], ladder, settings["overdue_every"])


def _wording(step, entries, today):
    count = len(entries)
    due = min((entry["due"] for entry in entries if entry["due"]), default=None)

    if step == HEADS_UP:
        return "Faculty in your division need an FET", f"{count} faculty in your division have a review coming up and do not have an FET yet."

    if step == COMING_UP and due:
        return f"FETs needed {when_phrase(today, due)}", f"These faculty submit their dossiers {when_phrase(today, due)} and still need an FET."

    if step == DUE_SOON and due:
        return f"FETs needed by {format_date(due)}", f"These faculty submit their dossiers on {format_date(due)} and still need an FET."

    return (
        "Faculty in your division still need an FET",
        "These dossiers are due or already in, and no FET has been assigned. The review cannot move until one is.",
    )


def fet_needed_reminders(entries, deans_by_division, today, settings):
    """One reminder per dean per step that falls today, listing the faculty at that step."""
    groups = {}

    for entry in entries:
        step = _step(entry, today, settings)

        if step and entry["division"] in deans_by_division:
            groups.setdefault((entry["division"], step), []).append(entry)

    emails = []

    for (division, step), group in sorted(groups.items()):
        subject, opener = _wording(step, group, today)
        lines = "\n".join(
            f"- {item['name']}{' (' + item['department'] + ')' if item['department'] else ''}, "
            f"{item['reviewType']} review, dossier due {format_date(item['due']) if item['due'] else 'now'}"
            for item in group
        )
        emails += [
            make_email("DE1", REMINDER, dean, f"DE1:{division}:{step}:{today.isoformat()}", subject,
                       [opener, lines, TEAM_RULE], link("Build a team", DEAN_ROLE, NEEDS_FET_PATH), subject)
            for dean in deans_by_division[division]
        ]

    return emails


async def load_fet_needed_entries():
    semesters = await load_academic_semesters()
    faculty = [person for person in await find_all_faculty() if is_reviewed_faculty(person)]
    reviews = await find_all_reviews()
    projected = projected_rows(faculty, reviews, semesters)
    due_now = due_fet_rows(faculty, lambda person: faculty_eligibility(person, semesters), reviews, semesters=semesters)

    return fet_needed_entries(reviews, projected, due_now, semesters)
