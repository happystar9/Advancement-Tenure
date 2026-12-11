from datetime import datetime, timezone

from app.lib.table.needs_fet_years import (
    FET_ASSIGNED_STATUS,
    NEEDS_FET_STATUS,
    UPCOMING_STATUS,
    clock_reviews,
    current_rows,
    projected_rows,
    year_options,
    year_rows,
)

TODAY = datetime(2026, 11, 17, tzinfo=timezone.utc)


def person(faculty_id=1, **fields):
    return {
        "id": faculty_id,
        "firstName": "Ada",
        "lastName": "Lovelace",
        "rank": "Assistant Professor",
        "tenureStatus": "On Track",
        "employmentStart": "2024-08-19",
        "hasInterimReview": False,
        "tenureReduction": None,
        **fields,
    }


def test_clock_reviews_place_interim_and_tenure_in_their_academic_years():
    reviews = clock_reviews(person())

    assert [(kind, year) for kind, year, _starts_on in reviews] == [
        ("interim", "2025–26"),
        ("tenure", "2028–29"),
    ]


def test_a_full_reduction_drops_interim():
    reviews = clock_reviews(person(tenureReduction="5"))

    assert [kind for kind, _year, _starts_on in reviews] == ["tenure"]


def test_projected_rows_are_upcoming_until_the_review_semester_starts():
    rows = projected_rows([person()], [], today=TODAY)
    by_type = {row["reviewType"]: row for row in rows}

    assert by_type["Interim"]["status"] == NEEDS_FET_STATUS
    assert by_type["Interim"]["isNeedsAction"] is True
    assert by_type["Tenure"]["status"] == UPCOMING_STATUS
    assert by_type["Tenure"]["isNeedsAction"] is False
    assert by_type["Tenure"]["year"] == "2028–29"


def test_projected_rows_skip_reviews_that_already_exist():
    reviews = [{"facultyId": 1, "reviewType": "advancement_+_interim", "dateStarted": "2026-01-12"}]
    rows = projected_rows([person()], reviews, today=TODAY)

    assert [row["reviewType"] for row in rows] == ["Tenure"]


def test_projected_rows_skip_faculty_off_the_tenure_clock():
    assert projected_rows([person(tenureStatus="Tenured")], [], today=TODAY) == []


def test_a_year_lists_its_reviews_with_their_outcome_and_its_projections():
    review_rows = [
        {"id": "10", "year": "2025–26", "hasFetTeam": True},
        {"id": "11", "year": "2025–26", "hasFinalDecision": True, "fetOutcome": "Recommended"},
        {"id": "12", "year": "2024–25"},
    ]
    projected = [{"id": "due-1-tenure", "year": "2025–26"}, {"id": "due-2-tenure", "year": "2027–28"}]
    rows = year_rows(review_rows, projected, "2025–26")

    assert [row["id"] for row in rows] == ["10", "11", "due-1-tenure"]
    assert rows[0]["fetStatus"] == FET_ASSIGNED_STATUS
    assert rows[1]["fetStatus"] == "Recommended"


def test_current_lists_everyone_waiting_whatever_their_year():
    review_rows = [
        {"id": "10", "year": "2024–25", "adminStage": "needs-fet"},
        {"id": "11", "year": "2026–27", "adminStage": "preparing"},
    ]
    rows = current_rows(review_rows, [{"id": "due-3", "year": "2026–27"}])

    assert [row["id"] for row in rows] == ["10", "due-3"]
    assert {row["fetStatus"] for row in rows} == {NEEDS_FET_STATUS}


def test_current_adds_those_still_upcoming_this_academic_year():
    projected = [
        {"id": "due-4-tenure", "facultyId": "4", "year": "2026–27", "isNeedsAction": False},
        {"id": "due-5-tenure", "facultyId": "5", "year": "2027–28", "isNeedsAction": False},
        {"id": "due-3-interim", "facultyId": "3", "year": "2026–27", "isNeedsAction": True},
    ]
    due = [{"id": "due-3", "facultyId": "3", "year": "2026–27"}]
    rows = current_rows([], due, projected, today=TODAY)

    assert [row["id"] for row in rows] == ["due-3", "due-4-tenure"]


def test_year_options_include_the_current_year_and_future_projections():
    years = year_options([{"year": "2024–25"}], [{"year": "2028–29"}], today=TODAY)

    assert years == ["2024–25", "2026–27", "2028–29"]
