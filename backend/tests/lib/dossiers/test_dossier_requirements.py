from app.lib.dossiers.dossier_requirements import category_requirement, dossier_progress
from app.lib.dossiers.dossier_submit import REQUIRED_DOSSIER_LABELS
from app.lib.dossiers.landing_review_steps import landing_review_steps


def category(name, files=0, nested=0):
    return {
        "name": name,
        "items": [{"id": index} for index in range(files)],
        "folders": [{"items": [{"id": "n"}] * nested, "folders": []}] if nested else [],
    }


def test_student_evaluations_are_required_like_the_submit_check():
    assert category_requirement("Student evaluations") == "required"
    assert category_requirement("Service to Snow") == "encouraged"
    assert category_requirement("MOUs/LOAs") is None


def test_progress_counts_files_inside_folders():
    categories = [category(label, files=1) for label in REQUIRED_DOSSIER_LABELS[:-1]]
    categories.append(category("Student evaluations", nested=1))
    categories.append(category("Service to Snow", files=2))

    progress = dossier_progress(categories)

    assert progress["required"] == {"started": 7, "total": 7}
    assert progress["encouraged"] == {"started": 1, "total": 5}
    assert progress["hasRequiredFiles"] is True


def test_missing_student_evaluations_blocks_submitting():
    categories = [category(label, files=1) for label in REQUIRED_DOSSIER_LABELS if label != "Student evaluations"]

    assert dossier_progress(categories)["hasRequiredFiles"] is False


def steps(**changes):
    values = {
        "walk": {},
        "progress": dossier_progress([]),
        "is_submitted": False,
        "letter_status": {},
        "fet_team": [],
        "deadlines": {"dossierDue": "2027-01-22T00:00:00"},
    }

    return {step["id"]: step for step in landing_review_steps(**{**values, **changes})}


def test_unsubmitted_dossier_is_the_current_step():
    shown = steps()

    assert shown["prepare-dossier"]["isCurrent"] is True
    assert shown["prepare-dossier"]["lines"][0] == {
        "label": "Due",
        "date": "2027-01-22",
        "isDeadline": True,
        "isDone": False,
        "isOverdue": False,
    }
    assert shown["prepare-dossier"]["lines"][1] == {"text": "Required: 0/7"}


def test_past_deadlines_are_overdue_until_done_or_settled():
    past = {"dossierDue": "2020-01-10", "letterDue": "2020-03-06"}

    assert steps(deadlines=past)["prepare-dossier"]["lines"][0]["isOverdue"] is True
    assert steps(deadlines=past)["fet-review"]["lines"][0]["isOverdue"] is True
    assert steps(deadlines=past, is_submitted=True)["prepare-dossier"]["lines"][0]["isOverdue"] is False
    assert steps(deadlines=past, is_settled=True)["fet-review"]["lines"][0]["isOverdue"] is False


def test_shared_letter_waits_on_the_faculty_response():
    shown = steps(is_submitted=True, letter_status={"isShared": True})

    assert shown["fet-review"]["status"] == "Letter sent"
    assert shown["respond-lor"]["tone"] == "action"
    assert shown["respond-lor"]["isCurrent"] is True


def test_roster_lists_the_lead_first():
    team = [{"id": "2", "name": "Bo", "role": "Member"}, {"id": "1", "name": "Ann", "role": "Lead"}]

    assert steps(fet_team=team)["fet-review"]["roster"]["people"] == [
        {"id": "1", "name": "Ann", "isLead": True},
        {"id": "2", "name": "Bo", "isLead": False},
    ]


def test_ended_review_shows_ended_early_on_the_timeline():
    step = steps(walk={"finalReview": "ended"}, is_submitted=True)["admin-review"]

    assert step["status"] == "Ended early by admin"
    assert step["tone"] == "done"


def test_deadline_lines_are_done_once_the_faculty_part_is_done():
    shown = steps(
        is_submitted=True,
        letter_status={"isShared": True, "hasMyResponse": True},
        deadlines={"dossierDue": "2027-01-22", "letterDue": "2027-02-10", "responseDue": "2027-02-24"},
    )

    assert shown["prepare-dossier"]["lines"][0]["isDone"] is True
    assert shown["fet-review"]["lines"][0]["isDone"] is True
    assert shown["respond-lor"]["lines"][0]["isDone"] is True


def test_admin_start_date_is_not_a_deadline():
    shown = steps(deadlines={"atcStartsOn": "2027-03-01"})

    assert shown["admin-review"]["lines"][0] == {"label": "A&T begins", "date": "2027-03-01"}
