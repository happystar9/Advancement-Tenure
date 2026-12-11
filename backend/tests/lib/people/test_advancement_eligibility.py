from datetime import date, timedelta

import pytest

from app.lib.people.advancement_eligibility import advancement_eligibility
from app.lib.people.review_schedule import advancement_semester
from app.lib.semester_sequence import previous_semester, semester_dates

TODAY = date(2026, 10, 7)
SPRING = date(2027, 3, 1)


def eligibility(**changes):
    values = {
        "rank": "Assistant Professor",
        "rank_started_on": date(2019, 8, 19),
        "has_terminal_degree": False,
        "wants_advancement": None,
        "application_dates": None,
        "today": TODAY,
    }
    values.update(changes)

    return advancement_eligibility(**values)


def test_assistant_with_more_than_ten_semesters_can_apply_for_associate():
    result = eligibility()

    assert result["isEligible"] is True
    assert result["status"] == "eligible"
    assert result["targetRank"] == "Associate Professor"
    assert result["targetRankLabel"] == "Associate Professor"


def test_ten_completed_semesters_is_enough_for_associate():
    result = eligibility(rank_started_on=date(2021, 8, 18))

    assert result["isEligible"] is True
    assert result["targetRankLabel"] == "Associate Professor"
    assert result["reason"] == (
        "You have completed 10 semesters as Assistant Professor. "
        "Assistant Professors advance in their 10th semester in rank. "
        "For you that is Spring 2026, and you may opt in from Fall 2025."
    )


def test_assistant_may_opt_in_the_semester_before_the_tenth():
    result = eligibility(rank_started_on=date(2022, 8, 15))

    assert result["isEligible"] is True
    assert "For you that is Spring 2027, and you may opt in from Fall 2026." in result["reason"]


def test_opt_in_opens_on_the_first_day_of_the_semester_before():
    day_before = eligibility(rank_started_on=date(2022, 8, 15), today=date(2026, 8, 17))
    first_day = eligibility(rank_started_on=date(2022, 8, 15), today=date(2026, 8, 18))

    assert day_before["isEligible"] is False
    assert day_before["eligibleOn"] == "2026-08-18"
    assert day_before["message"] == "Eligible in Fall 2026."
    assert first_day["isEligible"] is True


def test_newer_assistant_is_estimated_in_a_later_term():
    result = eligibility(rank_started_on=date(2023, 8, 21))

    assert result["message"] == "Eligible in Fall 2027."
    assert result["eligibleOn"] == "2027-08-18"


def test_tenured_assistant_opens_in_the_spring_before_the_fall_after_ten_semesters():
    untenured = eligibility(rank_started_on=date(2022, 8, 15), today=date(2026, 12, 1))
    tenured = eligibility(rank_started_on=date(2022, 8, 15), today=date(2026, 12, 1), tenure_status="Tenured")

    assert untenured["isEligible"] is True
    assert tenured["isEligible"] is False
    assert tenured["message"] == "Eligible in Spring 2027."
    assert tenured["eligibleOn"] == "2027-01-10"


def test_associate_with_a_terminal_degree_opens_in_the_sixteenth_semester():
    before = eligibility(
        rank="Associate Professor", rank_started_on=date(2019, 8, 19), has_terminal_degree=True,
    )
    opened = eligibility(
        rank="Associate Professor", rank_started_on=date(2019, 8, 19), has_terminal_degree=True,
        today=date(2027, 1, 10),
    )

    assert before["message"] == "Eligible in Spring 2027."
    assert opened["isEligible"] is True
    assert "For you that is Fall 2027, and you may opt in from Spring 2027." in opened["reason"]


def test_associate_with_a_terminal_degree_is_eligible_after_16_semesters():
    result = eligibility(
        rank="Associate Professor", rank_started_on=date(2018, 8, 20), has_terminal_degree=True,
    )

    assert result["isEligible"] is True
    assert result["targetRankLabel"] == "Professor"


def test_associate_without_a_terminal_degree_waits_for_20_semesters():
    result = eligibility(rank="Associate Professor", rank_started_on=date(2018, 8, 20))

    assert result["isEligible"] is False
    assert result["message"] == "Eligible in Spring 2028."


def test_instructor_applies_in_the_semester_before_interim():
    early = eligibility(rank="Instructor", rank_started_on=date(2026, 8, 18))
    ready = eligibility(rank="Instructor", rank_started_on=date(2025, 8, 18))
    during = eligibility(
        rank="Instructor", rank_started_on=date(2024, 8, 18), today=date(2026, 3, 1),
    )

    assert early["isEligible"] is False
    assert early["message"] == "Eligible in Fall 2027, before your interim review."
    assert early["targetRankLabel"] == "Assistant Professor"
    assert ready["isEligible"] is True
    assert ready["reason"] == (
        "Your interim review is Spring 2027. "
        "Apply for Assistant Professor before that review starts."
    )
    assert during["isEligible"] is False
    assert during["message"] == "Eligible in Fall 2026."


def test_instructor_after_interim_applies_in_a_later_fall():
    result = eligibility(rank="Instructor", rank_started_on=date(2024, 8, 18), today=SPRING)

    assert result["message"] == "Eligible in Fall 2027."


def test_instructor_can_apply_in_fall_after_the_interim_semester():
    result = eligibility(rank="Instructor", rank_started_on=date(2024, 8, 18))

    assert result["isEligible"] is True


def test_professor_and_lecturer_have_no_further_rank():
    professor = eligibility(rank="Professor")
    lecturer = eligibility(rank="Lecturer")

    assert professor["status"] == "unavailable"
    assert "highest academic rank" in professor["message"]
    assert lecturer["status"] == "unavailable"
    assert professor["targetRank"] is None


def test_only_professor_is_the_highest_rank():
    assert eligibility(rank="Professor")["isHighestRank"] is True
    assert eligibility(rank="Lecturer")["isHighestRank"] is False
    assert eligibility(rank="Associate Professor", rank_started_on=date(2018, 8, 20))["isHighestRank"] is False


def test_missing_rank_start_cannot_be_estimated():
    result = eligibility(rank_started_on=None)

    assert result["status"] == "unavailable"
    assert "rank start date" in result["message"]


def test_opted_in_faculty_wait_for_a_team_assignment():
    result = eligibility(wants_advancement=True)

    assert result["status"] == "pending"
    assert result["isEligible"] is False
    assert result["targetRankLabel"] == "Associate Professor"
    assert "completed" in result["reason"]
    assert "Faculty Evaluation Team" in result["message"]


def test_professor_applications_are_limited_to_twice_in_four_years():
    result = eligibility(
        rank="Associate Professor",
        rank_started_on=date(2017, 8, 16),
        has_terminal_degree=True,
        application_dates=[date(2023, 9, 8), date(2025, 9, 8)],
    )

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2027-09-08"
    assert result["message"] == (
        "You can apply again on September 8, 2027. "
        "Advancement applications are limited to twice in any four-year period."
    )


@pytest.mark.parametrize("rank, rank_started_on", [
    ("Instructor", date(2024, 8, 18)),
    ("Assistant Professor", date(2019, 8, 19)),
    ("Associate Professor", date(2017, 8, 16)),
])
def test_every_rank_is_limited_to_twice_in_a_rolling_four_years(rank, rank_started_on):
    result = eligibility(
        rank=rank,
        rank_started_on=rank_started_on,
        has_terminal_degree=True,
        application_dates=[date(2023, 3, 1), date(2025, 2, 1)],
    )

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2027-03-01"


def test_rolling_window_reopens_four_years_after_the_older_application():
    dates = [date(2023, 3, 1), date(2025, 2, 1)]
    day_before = eligibility(application_dates=dates, today=date(2027, 2, 28))
    reopened = eligibility(application_dates=dates, today=date(2027, 3, 1))

    assert day_before["isEligible"] is False
    assert reopened["isEligible"] is True


def test_rolling_window_is_not_a_calendar_year_window():
    # Calendar years 2023 and 2026 are four years apart, but March 2023 is
    # more than four years before the April 2027 check, so it no longer counts.
    result = eligibility(
        application_dates=[date(2023, 3, 1), date(2026, 2, 1)], today=date(2027, 4, 1),
    )

    assert result["isEligible"] is True


def test_one_application_in_four_years_does_not_trigger_the_limit():
    result = eligibility(application_dates=[date(2025, 2, 1)])

    assert result["isEligible"] is True


def test_three_past_applications_wait_for_the_second_most_recent_to_expire():
    result = eligibility(
        application_dates=[date(2022, 11, 1), date(2023, 3, 1), date(2025, 2, 1)],
    )

    assert result["eligibleOn"] == "2027-03-01"


def test_a_second_application_in_the_same_year_waits_until_next_year():
    result = eligibility(
        rank="Associate Professor",
        rank_started_on=date(2017, 8, 16),
        has_terminal_degree=True,
        application_dates=[date(2026, 9, 8)],
    )

    assert result["message"] == "You already applied this year. You can apply again in 2027."


def test_banner_semester_start_sets_the_eligible_date():
    semesters = [
        {"academic_year": 2027, "term": "fall", "starts_on": "2027-08-23", "ends_on": "2027-12-17"},
    ]
    result = eligibility(rank_started_on=date(2023, 8, 21), semesters=semesters)

    assert result["message"] == "Eligible in Fall 2027."
    assert result["eligibleOn"] == "2027-08-23"


@pytest.mark.parametrize("rank, started_on, tenure_status, has_terminal_degree", [
    ("Instructor", date(2023, 4, 3), None, False),
    ("Assistant Professor", date(2021, 10, 1), "On Track", False),
    ("Assistant Professor", date(2021, 1, 5), "Tenured", False),
    ("Associate Professor", date(2018, 8, 20), None, True),
    ("Associate Professor", date(2016, 2, 1), None, False),
])
def test_opt_in_opens_the_semester_before_the_scheduled_advancement_semester(
    rank, started_on, tenure_status, has_terminal_degree,
):
    semester = advancement_semester({
        "rank": rank,
        "rankStartedOn": started_on,
        "tenureStatus": tenure_status,
        "hasTerminalDegree": has_terminal_degree,
    })
    assert semester is not None
    opens_on = semester_dates(None, *previous_semester(*semester))[0]
    values = {"rank": rank, "rank_started_on": started_on, "tenure_status": tenure_status,
              "has_terminal_degree": has_terminal_degree}

    assert eligibility(**values, today=opens_on - timedelta(days=1))["isEligible"] is False
    assert eligibility(**values, today=opens_on)["isEligible"] is True
