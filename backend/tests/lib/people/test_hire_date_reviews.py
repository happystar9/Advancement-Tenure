from datetime import date, datetime, timezone

from app.lib.fet_forms.review_deadlines import review_deadlines
from app.lib.people.advancement_eligibility import advancement_eligibility
from app.lib.table.review_eligibility import review_eligibility

FALL_2026 = datetime(2026, 9, 29, tzinfo=timezone.utc)


def rank_status(rank, started_on, today, has_terminal_degree=False):
    return advancement_eligibility(
        rank=rank,
        rank_started_on=started_on,
        has_terminal_degree=has_terminal_degree,
        today=today,
    )


def test_april_hire_waits_until_the_following_fall_to_apply_for_assistant():
    result = rank_status("Instructor", date(2024, 4, 15), date(2024, 10, 7))

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2025-08-18"
    assert result["message"] == "Eligible in Fall 2025, before your interim review."


def test_april_hire_follows_the_same_clock_as_an_august_hire_that_year():
    april = rank_status("Instructor", date(2024, 4, 15), date(2024, 10, 7))
    august = rank_status("Instructor", date(2024, 8, 18), date(2024, 10, 7))

    assert april["eligibleOn"] == august["eligibleOn"]
    assert april["message"] == august["message"]


def test_april_hire_may_apply_the_fall_before_the_interim_semester():
    result = rank_status("Instructor", date(2024, 4, 15), date(2025, 10, 7))

    assert result["isEligible"] is True
    assert result["reason"] == (
        "Your interim review is Spring 2026. "
        "Apply for Assistant Professor before that review starts."
    )


def test_april_hire_cannot_apply_during_the_interim_semester():
    result = rank_status("Instructor", date(2024, 4, 15), date(2026, 3, 1))

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2026-08-18"
    assert result["message"] == "Eligible in Fall 2026."


def test_april_hire_may_apply_again_the_fall_after_interim():
    result = rank_status("Instructor", date(2024, 4, 15), date(2026, 10, 7))

    assert result["isEligible"] is True
    assert result["message"] == "You may apply for advancement to Assistant Professor."


def test_january_hire_starts_the_clock_that_fall():
    january = rank_status("Instructor", date(2024, 1, 10), date(2024, 10, 7))
    august = rank_status("Instructor", date(2024, 8, 18), date(2024, 10, 7))

    assert january["eligibleOn"] == august["eligibleOn"] == "2025-08-18"
    assert january["message"] == "Eligible in Fall 2025, before your interim review."


def test_october_hire_starts_the_clock_the_following_fall():
    result = rank_status("Instructor", date(2024, 10, 1), date(2025, 10, 7))

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2026-08-18"
    assert result["message"] == "Eligible in Fall 2026, before your interim review."


def test_assistant_hired_in_april_2021_may_apply_for_associate_by_fall_2026():
    result = rank_status("Assistant Professor", date(2021, 4, 15), date(2026, 10, 7))

    assert result["isEligible"] is True
    assert result["targetRank"] == "Associate Professor"
    assert result["message"] == "You may apply for advancement to Associate Professor."


def test_assistant_hired_in_april_2022_may_opt_in_the_fall_before_spring_2027():
    result = rank_status("Assistant Professor", date(2022, 4, 15), date(2026, 10, 7))

    assert result["isEligible"] is True
    assert "For you that is Spring 2027, and you may opt in from Fall 2026." in result["reason"]


def test_associate_hired_in_april_with_a_terminal_degree_may_apply_after_16_semesters():
    result = rank_status("Associate Professor", date(2018, 4, 15), date(2026, 10, 7), True)

    assert result["isEligible"] is True
    assert result["targetRankLabel"] == "Professor"


def test_associate_hired_in_april_without_a_terminal_degree_waits_until_spring_2028():
    result = rank_status("Associate Professor", date(2018, 4, 15), date(2026, 10, 7))

    assert result["isEligible"] is False
    assert result["eligibleOn"] == "2028-01-10"
    assert result["message"] == "Eligible in Spring 2028."


def eligibility_flags(**changes):
    person = {
        "tenureStatus": "On Track",
        "rank": "Assistant Professor",
        "employmentStart": "2023-04-15",
        **changes,
    }

    return review_eligibility(person, today=FALL_2026)


def test_april_hire_is_flagged_for_interim_once_their_fourth_semester_starts():
    result = eligibility_flags()

    assert result["needsInterim"] is True
    assert result["needsTenure"] is False


def test_april_hire_is_not_flagged_for_interim_before_their_fourth_semester():
    result = eligibility_flags(employmentStart="2025-04-15")

    assert result["needsInterim"] is False
    assert result["needsTenure"] is False


def test_april_hire_is_flagged_for_tenure_once_their_tenth_semester_starts():
    result = eligibility_flags(employmentStart="2021-04-15")

    assert result["needsTenure"] is True
    assert result["needsInterim"] is False


def test_spring_interim_packet_date_puts_every_step_on_the_semester_fridays():
    semesters = [
        {"academic_year": 2025, "term": "spring", "starts_on": date(2026, 1, 12)},
        {"academic_year": 2026, "term": "fall", "starts_on": date(2026, 8, 17)},
    ]
    deadlines = review_deadlines(
        {"type": "interim", "date_started": "2025-09-08", "date_due": "2026-05-01"},
        semesters,
    )

    assert deadlines["dossierDue"] == "2026-01-23"
    assert deadlines["letterDue"] == "2026-03-06"
    assert deadlines["responseDue"] == "2026-03-20"
    assert deadlines["packetDue"] == "2026-05-01"
    assert deadlines["observationDue"] is None
    assert deadlines["comprehensiveDue"] is None
    assert deadlines["atcStartsOn"] == "2026-08-17"
