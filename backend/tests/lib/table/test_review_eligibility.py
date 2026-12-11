from datetime import datetime, timezone

from app.lib.table.review_eligibility import (
    needs_advancement_review,
    needs_interim_review,
    needs_tenure_review,
    review_eligibility,
)

TODAY = datetime(2026, 9, 29, tzinfo=timezone.utc)


def advancement(**person):
    return needs_advancement_review(person, TODAY)


def test_instructor_advancement_opens_in_the_fourth_semester_in_rank():
    # Fall 2024 rank start: semester 4 is spring 2026.
    assert advancement(rank="Instructor", rankStartedOn="2024-08-15") is True
    assert advancement(rank="Instructor", rankStartedOn="2025-08-15") is False


def test_tenured_assistant_advancement_is_the_fall_after_ten_semesters():
    tenured = {"rank": "Assistant Professor", "tenureStatus": "Tenured"}

    assert advancement(**tenured, rankStartedOn="2021-08-15") is True
    assert advancement(**tenured, rankStartedOn="2022-08-15") is False


def test_untenured_assistant_advancement_counts_from_the_last_rank_awarded_not_the_hire():
    # Hired fall 2016 as an Instructor. Semester 10 in rank: spring 2026 from fall 2021, spring 2027 from fall 2022.
    promoted = {"rank": "Assistant Professor", "tenureStatus": "On Track", "employmentStart": "2016-08-15"}

    assert advancement(**promoted, rankStartedOn="2021-08-15") is True
    assert advancement(**promoted, rankStartedOn="2022-08-15") is False


def test_advancement_falls_back_to_the_hire_date_without_a_rank_start():
    assert advancement(rank="Assistant Professor", tenureStatus="On Track", employmentStart="2021-08-15") is True
    assert advancement(rank="Assistant Professor", tenureStatus="On Track", employmentStart="2022-08-15") is False


def test_associate_advancement_depends_on_a_terminal_degree():
    associate = {"rank": "Associate Professor", "tenureStatus": "Tenured", "rankStartedOn": "2018-08-15"}

    assert advancement(**associate, hasTerminalDegree=True) is True
    assert advancement(**associate) is False


def test_advancement_needs_a_start_date_and_a_next_rank():
    assert advancement(rank="Assistant Professor") is False
    assert advancement(rank="Professor", rankStartedOn="2000-08-15") is False


def test_tenure_is_due_once_the_tenth_semester_starts():
    # Fall 2021 hire: semester 10 is spring 2026.
    assert needs_tenure_review("On Track", "2021-08-20", datetime(2026, 1, 12, tzinfo=timezone.utc)) is True
    assert needs_tenure_review("On Track", "2021-08-20", datetime(2025, 12, 20, tzinfo=timezone.utc)) is False


def test_tenure_uses_the_banner_spring_start_date():
    semesters = [{"academic_year": 2025, "term": "spring", "starts_on": "2026-01-20", "ends_on": "2026-05-10"}]
    before_spring = datetime(2026, 1, 15, tzinfo=timezone.utc)

    assert needs_tenure_review("On Track", "2021-08-20", before_spring) is True
    assert needs_tenure_review("On Track", "2021-08-20", before_spring, semesters) is False


def test_spring_hire_clock_waits_for_their_first_fall():
    # Counting spring 2021 as semester 1 would make fall 2022 the 4th semester.
    assert needs_interim_review("On Track", "2021-01-15", today=datetime(2022, 9, 1, tzinfo=timezone.utc)) is False
    assert needs_interim_review("On Track", "2021-01-15", today=datetime(2023, 1, 15, tzinfo=timezone.utc)) is True


def test_hire_after_fall_starts_counts_from_the_next_fall():
    assert needs_tenure_review("On Track", "2021-10-01", datetime(2026, 2, 1, tzinfo=timezone.utc)) is False
    assert needs_tenure_review("On Track", "2021-10-01", datetime(2027, 1, 15, tzinfo=timezone.utc)) is True


def test_tenure_reduction_moves_tenure_two_semesters_per_year():
    spring_2025 = datetime(2025, 1, 15, tzinfo=timezone.utc)

    assert needs_tenure_review("On Track", "2021-08-20", spring_2025) is False
    assert needs_tenure_review("On Track", "2021-08-20", spring_2025, tenure_reduction="1") is True


def test_tenure_reduction_moves_interim_too():
    spring_2022 = datetime(2022, 1, 15, tzinfo=timezone.utc)

    assert needs_interim_review("On Track", "2021-08-20", today=spring_2022) is False
    assert needs_interim_review("On Track", "2021-08-20", today=spring_2022, tenure_reduction="1") is True


def test_full_reduction_skips_interim_and_makes_tenure_due_in_the_first_semester():
    first_fall = datetime(2021, 9, 1, tzinfo=timezone.utc)

    assert needs_tenure_review("On Track", "2021-08-20", first_fall, tenure_reduction="5") is True
    assert needs_interim_review("On Track", "2021-08-20", today=first_fall, tenure_reduction="5") is False


def test_tenure_is_not_due_without_a_hire_date():
    assert needs_tenure_review("On Track", None, TODAY) is False


def test_ineligible_faculty_never_become_due_for_tenure_from_employment_time():
    assert needs_tenure_review(
        "Ineligible",
        "2010-01-01",
        TODAY,
    ) is False


def test_tenured_faculty_are_not_due_for_tenure():
    assert needs_tenure_review(
        "Tenured",
        "2010-01-01",
        TODAY,
    ) is False


def test_interim_is_due_once_the_fourth_semester_starts():
    # Fall 2023 hire: semester 4 is spring 2025.
    assert needs_interim_review("On Track", "2023-09-01", today=TODAY) is True


def test_interim_is_not_due_before_the_fourth_semester():
    assert needs_interim_review("On Track", "2025-08-20", today=TODAY) is False


def test_interim_is_no_longer_due_once_tenure_is_due():
    assert needs_interim_review("On Track", "2020-08-20", today=TODAY) is False


def test_interim_is_not_due_for_ineligible_or_tenured_faculty():
    assert needs_interim_review("Ineligible", "2023-09-01", today=TODAY) is False
    assert needs_interim_review("Tenured", "2023-09-01", today=TODAY) is False


def test_interim_is_due_for_tenure_track_instructors():
    assert needs_interim_review("On Track", "2023-09-01", today=TODAY) is True


def test_interim_is_cleared_when_an_interim_review_already_exists():
    assert needs_interim_review(
        "On Track",
        "2023-09-01",
        has_interim_review=True,
        today=TODAY,
    ) is False


def test_review_eligibility_reports_each_rule_independently():
    result = review_eligibility({
        "tenureStatus": "Tenured",
        "rank": "Associate Professor",
        "employmentStart": "2010-01-01",
    }, today=TODAY)

    assert result == {
        "needsAdvancement": True,
        "needsTenure": False,
        "needsInterim": False,
    }


def test_review_eligibility_flags_interim_for_tenure_track_faculty_in_window():
    result = review_eligibility({
        "tenureStatus": "On Track",
        "rank": "Assistant Professor",
        "employmentStart": "2023-09-01",
    }, today=TODAY)

    assert result["needsInterim"] is True
    assert result["needsTenure"] is False


def test_review_eligibility_passes_the_tenure_reduction_through():
    person = {"tenureStatus": "On Track", "rank": "Assistant Professor", "employmentStart": "2023-09-01"}

    assert review_eligibility({**person, "tenureReduction": "3"}, today=TODAY)["needsTenure"] is True


def test_interim_waits_for_the_banner_spring_start_date():
    semesters = [
        {"academic_year": 2024, "term": "spring", "starts_on": "2025-01-20", "ends_on": "2025-05-10"},
    ]
    before_start = datetime(2025, 1, 15, tzinfo=timezone.utc)

    assert needs_interim_review("On Track", "2023-09-01", today=before_start) is True
    assert needs_interim_review(
        "On Track", "2023-09-01", today=before_start, semesters=semesters,
    ) is False
