from datetime import datetime, timezone

from app.lib.table.advancement_rows import (
    NEEDS_OPT_IN,
    NOT_APPLYING,
    OPTED_IN,
    advancement_choice,
    advancement_projected_rows,
    current_advancement_rows,
    with_advancement_tags,
    year_advancement_rows,
)
from app.lib.table.needs_fet_years import NEEDS_FET_STATUS, UPCOMING_STATUS

TODAY = datetime(2026, 11, 17, tzinfo=timezone.utc)


def instructor(faculty_id=1, rank_started="2024-08-15", **fields):
    # Semester 4 in rank: spring 2026 for a fall 2024 start, spring 2027 for a fall 2025 start.
    return {
        "id": faculty_id,
        "firstName": "Ada",
        "lastName": "Lovelace",
        "rank": "Instructor",
        "tenureStatus": "Ineligible",
        "rankStartedOn": rank_started,
        **fields,
    }


def test_advancement_choice_reads_the_opt_in():
    assert advancement_choice(True) == OPTED_IN
    assert advancement_choice(False) == NOT_APPLYING
    assert advancement_choice(None) == NEEDS_OPT_IN


def test_projected_rows_land_in_the_year_advancement_opens():
    rows = advancement_projected_rows([instructor(), instructor(2, "2025-08-15")], [], today=TODAY)

    assert [(row["facultyId"], row["year"]) for row in rows] == [("1", "2025–26"), ("2", "2026–27")]
    assert all(row["reviewType"] == "Advancement" for row in rows)


def test_faculty_who_have_not_opted_in_are_tagged_and_not_waiting_on_a_fet():
    unanswered, declined = advancement_projected_rows(
        [instructor(), instructor(2, wantsAdvancement=False)], [], today=TODAY,
    )

    assert unanswered["status"] == NEEDS_OPT_IN
    assert unanswered["advancement"] == NEEDS_OPT_IN
    assert unanswered["isAwaitingOptIn"] is True
    assert unanswered["isNeedsAction"] is False
    assert declined["status"] == NOT_APPLYING


def test_opted_in_faculty_need_a_fet_once_their_semester_starts():
    started, upcoming = advancement_projected_rows(
        [instructor(wantsAdvancement=True), instructor(2, "2025-08-15", wantsAdvancement=True)], [], today=TODAY,
    )

    assert started["status"] == NEEDS_FET_STATUS
    assert started["isNeedsAction"] is True
    assert upcoming["status"] == UPCOMING_STATUS
    assert upcoming["isAwaitingOptIn"] is False


def test_projection_skips_an_advancement_review_that_year_or_later():
    later = [{"facultyId": 1, "reviewType": "advancement", "dateStarted": "2026-09-01"}]
    earlier = [{"facultyId": 1, "reviewType": "advancement", "dateStarted": "2023-09-01"}]
    other = [{"facultyId": 1, "reviewType": "tenure", "dateStarted": "2026-09-01"}]

    assert advancement_projected_rows([instructor()], later, today=TODAY) == []
    assert len(advancement_projected_rows([instructor()], earlier, today=TODAY)) == 1
    assert len(advancement_projected_rows([instructor()], other, today=TODAY)) == 1


def test_projection_skips_the_top_rank():
    assert advancement_projected_rows([instructor(rank="Professor")], [], today=TODAY) == []


def test_current_lists_eligible_faculty_through_this_year_who_are_not_listed_or_in_review():
    projected = [
        {"facultyId": "1", "year": "2025–26"},
        {"facultyId": "2", "year": "2026–27"},
        {"facultyId": "3", "year": "2027–28"},
        {"facultyId": "4", "year": "2025–26"},
        {"facultyId": "5", "year": "2025–26"},
    ]
    listed = [{"facultyId": "4"}]
    rows = current_advancement_rows(listed, projected, {"5"}, today=TODAY)

    assert [row["facultyId"] for row in rows] == ["1", "2"]


def test_a_year_adds_only_that_years_unlisted_advancement_rows():
    projected = [
        {"facultyId": "1", "year": "2026–27"},
        {"facultyId": "2", "year": "2026–27"},
        {"facultyId": "3", "year": "2027–28"},
    ]
    rows = year_advancement_rows([{"facultyId": "2"}], projected, "2026–27")

    assert [row["facultyId"] for row in rows] == ["1"]


def test_tags_mark_a_tenure_row_that_could_combine_with_advancement():
    faculty = [instructor(), instructor(2, "2025-08-15", wantsAdvancement=False), instructor(3, "2030-08-15")]
    rows = [
        {"facultyId": "1", "year": "2026–27", "reviewType": "Tenure"},
        {"facultyId": "2", "year": "2026–27", "reviewType": "Interim"},
        {"facultyId": "3", "year": "2026–27", "reviewType": "Tenure"},
        {"facultyId": "9", "year": "2026–27", "reviewType": "Advancement + Tenure"},
    ]
    tagged = with_advancement_tags(rows, faculty)

    assert [row.get("advancement") for row in tagged] == [NEEDS_OPT_IN, NOT_APPLYING, None, OPTED_IN]


def test_tags_keep_a_rows_own_advancement_choice():
    rows = [{"facultyId": "1", "year": "2026–27", "advancement": NOT_APPLYING}]

    assert with_advancement_tags(rows, [instructor(wantsAdvancement=True)])[0]["advancement"] == NOT_APPLYING
