from datetime import date

from app.lib.people.tenure_clock_summary import tenure_clock_summary

FALL_HIRE = {"tenureStatus": "On Track", "employmentStart": "2020-08-17", "hasInterimReview": False}


def summary(today, **changes):
    return tenure_clock_summary({**FALL_HIRE, **changes}, today=today)


def test_labels_the_fourth_and_tenth_clock_semesters():
    result = summary(date(2021, 9, 1))

    assert result["interimSemester"] == "Spring 2022"
    assert result["tenureSemester"] == "Spring 2025"
    assert result["needsInterim"] is False
    assert result["isInterimAhead"] is True


def test_interim_is_needed_from_the_fourth_semester():
    assert summary(date(2022, 2, 1))["needsInterim"] is True


def test_interim_stays_ahead_past_four_years_until_tenure_starts():
    assert summary(date(2024, 10, 1))["isInterimAhead"] is True
    assert summary(date(2025, 1, 9))["isInterimAhead"] is True
    assert summary(date(2025, 1, 10))["isInterimAhead"] is False


def test_a_tenure_reduction_moves_the_switch_earlier():
    result = summary(date(2024, 2, 1), tenureReduction="1")

    assert result["tenureSemester"] == "Spring 2024"
    assert result["isInterimAhead"] is False


def test_a_reduction_that_leaves_no_interim_points_to_tenure():
    result = summary(date(2020, 9, 1), tenureReduction="5")

    assert result["interimSemester"] is None
    assert result["isInterimAhead"] is False


def test_an_existing_interim_points_to_tenure():
    assert summary(date(2021, 9, 1), hasInterimReview=True)["isInterimAhead"] is False


def test_without_a_hire_date_interim_is_still_ahead():
    result = summary(date(2021, 9, 1), employmentStart=None)

    assert result["isInterimAhead"] is True
    assert result["interimSemester"] is None


def test_faculty_off_the_tenure_track_have_no_interim_ahead():
    assert summary(date(2021, 9, 1), tenureStatus="Tenured")["isInterimAhead"] is False
