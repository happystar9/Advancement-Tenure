from datetime import date

from app.lib.table.fet_progress import fet_progress
from app.lib.table.table_rows import to_faculty_table_row, to_review_table_row
from app.lib.table.table_status import at_status, faculty_status, review_status, review_step

SEMESTERS = [{"starts_on": "2026-08-20", "ends_on": "2026-12-15"}]
IN_GRACE = date(2026, 12, 2)
AFTER_GRACE = date(2026, 12, 16)
DEFAULT_RECOMMEND = {
    "id": 4,
    "facultyId": 9,
    "reviewType": "interim",
    "type": "interim",
    "isFetForward": True,
    "isAtForward": True,
    "atChangedAt": "2026-11-17T18:00:00Z",
    "isProvostForward": True,
    "isPresApprove": True,
    "dateDue": "2027-04-01",
}


def _president(item, today):
    return next(step for step in fet_progress(item, SEMESTERS, today) if step["id"] == "president")


def test_progress_keeps_the_president_open_during_grace():
    step = _president(DEFAULT_RECOMMEND, IN_GRACE)

    assert step["status"] == "In progress"
    assert step["detail"] == "Recommended by default; can change until Dec 15, 2026"


def test_progress_records_the_president_once_grace_ends():
    assert _president(DEFAULT_RECOMMEND, AFTER_GRACE)["status"] == "Done"
    assert _president({**DEFAULT_RECOMMEND, "presChangedAt": "2026-11-20"}, IN_GRACE)["status"] == "Done"


def test_statuses_wait_on_the_president_during_grace():
    assert review_step(DEFAULT_RECOMMEND, semesters=SEMESTERS, today=IN_GRACE) == "President"
    assert review_status(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) == "Forwarded"
    assert faculty_status(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) == "With President"
    assert at_status(DEFAULT_RECOMMEND, SEMESTERS, IN_GRACE) == "President"


def test_statuses_finish_once_grace_ends():
    assert review_step(DEFAULT_RECOMMEND, semesters=SEMESTERS, today=AFTER_GRACE) == "Complete"
    assert review_status(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) == "Approved"
    assert faculty_status(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) == "Complete"
    assert at_status(DEFAULT_RECOMMEND, SEMESTERS, AFTER_GRACE) == "Complete"


def test_review_rows_are_not_complete_during_grace():
    row = to_review_table_row(DEFAULT_RECOMMEND, semesters=SEMESTERS, today=IN_GRACE)
    later = to_review_table_row(DEFAULT_RECOMMEND, semesters=SEMESTERS, today=AFTER_GRACE)

    assert (row["inReview"], row["fetOutcome"], row["hasFinalDecision"]) == ("In review", "With President", False)
    assert (later["inReview"], later["fetOutcome"], later["hasFinalDecision"]) == ("Complete", "Approved", True)


def test_faculty_rows_read_grace_from_the_latest_review():
    row = to_faculty_table_row({"id": 9, "latestReview": DEFAULT_RECOMMEND}, SEMESTERS, IN_GRACE)

    assert (row["status"], row["currentStep"], row["hasFinalDecision"]) == ("With President", "President", False)
