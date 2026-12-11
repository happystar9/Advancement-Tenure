"""The four steps a faculty member sees for their review on the landing page: prepare the dossier,
FET review, respond to the letter, and admin review. Lines with a date carry it as `date` so the
page formats it; other lines are plain `text`. Deadline lines say whether their part is done and
whether it is overdue.
"""

from app.lib.table.overdue import is_overdue

ADMIN_STATUS_LABELS = {
    "idle": "Not started",
    "waiting": "In progress",
    "done": "Complete",
    "ended": "Ended early by admin",
}
STEP_DURATIONS = {
    "prepare-dossier": "About 2 weeks",
    "fet-review": "About 6 weeks",
    "respond-lor": "About 2 weeks",
    "admin-review": "About 2 semesters",
}
INTERVIEW_NOTE = "The A&T Committee may set up an interview with you as part of the review process."


def _due(value, is_done, is_settled=False):
    if not value:
        return []

    date = str(value)[:10]

    return [{
        "label": "Due",
        "date": date,
        "isDeadline": True,
        "isDone": bool(is_done),
        "isOverdue": is_overdue(date, bool(is_done) or is_settled),
    }]


def _starts(value, label):
    return [{"label": label, "date": str(value)[:10]}] if value else []


def _prepare_dossier_step(walk, progress, is_submitted, deadlines, is_settled):
    is_locked = walk.get("edit") == "done"
    required = progress["required"]
    encouraged = progress["encouraged"]

    if is_locked:
        status = "Locked"
    else:
        status = "Shared with FET" if is_submitted else "Not shared yet"

    return {
        "id": "prepare-dossier",
        "number": 1,
        "title": "Prepare Dossier",
        "linkLabel": "Open dossier",
        "tone": "done" if is_locked else "action",
        "status": status,
        "lines": [
            *_due(deadlines.get("dossierDue") or walk.get("editDue"), is_submitted or is_locked, is_settled),
            {"text": f"Required: {required['started']}/{required['total']}"},
            {"text": f"Optional: {encouraged['started']}/{encouraged['total']}"},
        ],
    }


def _is_lead(member):
    return str(member.get("role") or "").strip().lower() in ("lead", "fet_lead")


def _roster(fet_team):
    members = [member for member in fet_team or [] if member]
    lead = next((member for member in members if _is_lead(member)), None)
    ordered = ([lead] if lead else []) + [member for member in members if member is not lead]
    people = []

    for member in ordered:
        name = str(member.get("name") or "").strip()

        if name:
            people.append({"id": member.get("id") or name, "name": name, "isLead": member is lead})

    return {"people": people}


def _fet_review_step(is_submitted, letter_status, fet_team, deadlines, is_settled):
    if letter_status.get("isShared"):
        tone, status = "done", "Letter sent"
    else:
        tone = "waiting" if is_submitted else "idle"
        status = "Waiting on letter" if is_submitted else "Waiting on dossier"

    return {
        "id": "fet-review",
        "number": 2,
        "title": "FET Review",
        "tone": tone,
        "status": status,
        "lines": _due(deadlines.get("letterDue"), letter_status.get("isShared"), is_settled),
        "roster": _roster(fet_team),
    }


def _respond_tone(letter_status, has_leadership_responses):
    if not letter_status.get("isShared"):
        return "idle"

    if not letter_status.get("hasMyResponse"):
        return "action"

    return "done" if has_leadership_responses else "waiting"


def _respond_step(walk, letter_status, deadlines, is_settled):
    has_leadership = bool(letter_status.get("hasChairResponse") and letter_status.get("hasDeanResponse"))

    return {
        "id": "respond-lor",
        "number": 3,
        "title": "Respond to Letter of Recommendation",
        "linkLabel": "Open responses",
        "tone": _respond_tone(letter_status, has_leadership),
        "lines": _due(
            deadlines.get("responseDue") or walk.get("respondDue"), letter_status.get("hasMyResponse"), is_settled,
        ),
        "checklist": [
            {"id": "letter", "label": "Recommendation letter", "isDone": bool(letter_status.get("isShared"))},
            {"id": "leadership", "label": "Dean and chair", "isDone": has_leadership},
            {"id": "mine", "label": "My response", "isDone": bool(letter_status.get("hasMyResponse"))},
        ],
    }


# An admin can end a review early; the faculty member sees that it ended, never why.
def _admin_review_step(walk, deadlines):
    status = walk.get("finalReview") or "idle"

    return {
        "id": "admin-review",
        "number": 4,
        "title": "Under Admin Review",
        "tone": "done" if status == "ended" else status,
        "status": ADMIN_STATUS_LABELS.get(status, ADMIN_STATUS_LABELS["idle"]),
        "lines": [*_starts(deadlines.get("atcStartsOn"), "A&T begins"), {"text": INTERVIEW_NOTE}],
        "laterSteps": ["Dean", "A&T Committee", "Provost"],
    }


def _with_current(steps, is_submitted):
    for step in steps:
        step["isSettled"] = step["tone"] == "done" or (step["id"] == "prepare-dossier" and is_submitted)

    current = next((step for step in steps if not step["isSettled"]), None)

    for step in steps:
        step["isCurrent"] = current is not None and step["id"] == current["id"]
        step["duration"] = STEP_DURATIONS.get(step["id"], "")

    return steps


def landing_review_steps(*, walk, progress, is_submitted, letter_status, fet_team, deadlines, is_settled=False):
    walk = walk or {}
    letter_status = letter_status or {}
    deadlines = deadlines or {}

    return _with_current([
        _prepare_dossier_step(walk, progress, is_submitted, deadlines, is_settled),
        _fet_review_step(is_submitted, letter_status, fet_team, deadlines, is_settled),
        _respond_step(walk, letter_status, deadlines, is_settled),
        _admin_review_step(walk, deadlines),
    ], is_submitted)
