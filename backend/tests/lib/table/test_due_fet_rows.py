from datetime import datetime, timezone

from app.lib.table.due_fet_rows import (
    NEEDS_FET_STAGE,
    due_fet_rows,
    due_review_type,
    faculty_with_current_fet_review,
)

TODAY = datetime(2026, 11, 11, tzinfo=timezone.utc)
NOTHING_DUE = {
    "needsAdvancement": False,
    "needsTenure": False,
    "needsInterim": False,
}


def eligibility(**due):
    return {**NOTHING_DUE, **due}


def person(faculty_id=1, **fields):
    return {
        "id": faculty_id,
        "firstName": "Ada",
        "lastName": "Lovelace",
        "rank": "Assistant Professor",
        "tenureStatus": "On Track",
        "department": "Information Technology",
        "division": "Professional Studies",
        "deanName": "Grace Hopper",
        "wantsAdvancement": None,
        **fields,
    }


def review(faculty_id=1, review_type="tenure", started="2026-09-01", **fields):
    return {"facultyId": faculty_id, "reviewType": review_type, "dateStarted": started, **fields}


def test_tenure_and_interim_do_not_need_an_opt_in():
    assert due_review_type(eligibility(needsTenure=True), None) == "tenure"
    assert due_review_type(eligibility(needsInterim=True), None) == "interim"


def test_advancement_needs_an_opt_in():
    assert due_review_type(eligibility(needsAdvancement=True), None) is None
    assert due_review_type(eligibility(needsAdvancement=True), False) is None
    assert due_review_type(eligibility(needsAdvancement=True), True) == "advancement"


def test_opted_in_advancement_combines_with_tenure_or_interim():
    both_tenure = eligibility(needsTenure=True, needsAdvancement=True)
    both_interim = eligibility(needsInterim=True, needsAdvancement=True)

    assert due_review_type(both_tenure, True) == "advancement_+_tenure"
    assert due_review_type(both_interim, True) == "advancement_+_interim"


def test_annual_alone_does_not_need_a_fet():
    assert due_review_type(eligibility(), True) is None


def test_open_fet_review_blocks_a_due_row():
    reviews = [review(started="2024-09-01")]

    assert faculty_with_current_fet_review(reviews, TODAY) == {"1"}


def test_finished_review_this_year_blocks_a_due_row():
    reviews = [review(isBotApprove=True)]

    assert faculty_with_current_fet_review(reviews, TODAY) == {"1"}


def test_finished_review_from_an_earlier_year_does_not_block():
    reviews = [review(started="2023-09-01", isBotApprove=True)]

    assert faculty_with_current_fet_review(reviews, TODAY) == set()


def test_annual_reviews_do_not_block():
    reviews = [review(review_type="annual")]

    assert faculty_with_current_fet_review(reviews, TODAY) == set()


def test_due_row_lists_the_upcoming_review_for_the_needs_fet_stage():
    rows = due_fet_rows([person()], lambda _: eligibility(needsTenure=True), [], TODAY)

    assert len(rows) == 1
    row = rows[0]
    assert row["id"] == "due-1"
    assert row["facultyId"] == "1"
    assert row["reviewType"] == "Tenure"
    assert row["adminStage"] == NEEDS_FET_STAGE
    assert row["dean"] == "Grace Hopper"
    assert row["division"] == "Professional Studies"
    assert row["year"] == "2026–27"
    assert row["isDueByCalculation"] is True


def test_due_rows_skip_faculty_with_a_current_review_or_nothing_due():
    faculty = [person(1), person(2), person(3)]
    due = {1: eligibility(needsTenure=True), 2: eligibility(needsInterim=True), 3: eligibility()}
    reviews = [review(faculty_id=2, review_type="interim")]

    rows = due_fet_rows(faculty, lambda item: due[item["id"]], reviews, TODAY)

    assert [row["facultyId"] for row in rows] == ["1"]


def test_a_review_ended_early_does_not_keep_someone_off_needs_a_fet():
    reviews = [{"facultyId": "1", "reviewType": "interim", "dateStarted": "2026-09-08", "endedEarlyAt": "2026-11-30"}]

    assert faculty_with_current_fet_review(reviews, TODAY) == set()
