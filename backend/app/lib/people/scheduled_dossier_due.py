"""The next scheduled dossier due date shown on a faculty member's landing page, before any
review is open. An open review's own due date takes over once one exists.
"""

from datetime import datetime

from app.lib.fet_forms.review_deadlines import STEP_DUE_WEEKS
from app.lib.school_zone import SCHOOL_ZONE
from app.lib.people.review_schedule import advancement_semester, interim_semester, tenure_semester
from app.lib.semester_sequence import semester_dates, semester_week_friday
from app.lib.table.overdue import is_overdue

INTERIM_LABEL = "Interim review"
TENURE_LABEL = "Tenure review"
ADVANCEMENT_LABEL = "Rank advancement"
LABEL_ORDER = {INTERIM_LABEL: 0, TENURE_LABEL: 1, ADVANCEMENT_LABEL: 2}
NO_DUE = {"label": "", "date": "", "isOverdue": False}


def _dossier_due(semester, semesters):
    if not semester:
        return None

    year, term = semester

    return semester_week_friday(semester_dates(semesters, year, term)[0], STEP_DUE_WEEKS["dossierDue"])


def _scheduled_options(person, semesters):
    options = [
        (INTERIM_LABEL, _dossier_due(interim_semester(person), semesters)),
        (TENURE_LABEL, _dossier_due(tenure_semester(person), semesters)),
    ]

    if person.get("wantsAdvancement") is True:
        options.append((ADVANCEMENT_LABEL, _dossier_due(advancement_semester(person), semesters)))

    return [(label, due) for label, due in options if due]


def scheduled_dossier_due(person, semesters, today=None):
    """{"label", "date", "isOverdue"} for the soonest upcoming scheduled review, or empty strings when none is coming."""
    current_day = today or datetime.now(SCHOOL_ZONE).date()
    upcoming = [
        (label, due) for label, due in _scheduled_options(person or {}, semesters)
        if due >= current_day
    ]

    if not upcoming:
        return dict(NO_DUE)

    label, due = min(upcoming, key=lambda option: (option[1], LABEL_ORDER[option[0]]))

    return {"label": label, "date": due.isoformat(), "isOverdue": is_overdue(due, today=current_day)}
