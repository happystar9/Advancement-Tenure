import pytest

from app.lib.people.faculty_record import tenure_base_year
from app.lib.people.faculty_record_access import reduction_choices
from app.lib.people.tenure_clock_preview import tenure_clock_preview


def preview(changed, hired="2021-08-20", track="On Track", reduction="", eligible=""):
    base = tenure_base_year({"first_hire_date": hired, "tenure_status": track})
    fields = {"hired": hired, "track": track, "tenureReduction": reduction, "tenureEligible": eligible}

    return tenure_clock_preview(fields, changed, base)


def test_reduction_sets_eligibility_and_moves_both_reviews():
    result = preview("tenureReduction", reduction="1")

    assert result["tenureEligible"] == "2026"
    assert result["interimReview"] == "Spring 2022"
    assert result["tenureReview"] == "Spring 2025"


def test_large_reduction_skips_interim():
    result = preview("tenureReduction", reduction="5")

    assert result["interimReview"] == "Not needed"
    assert result["tenureReview"] == "Fall 2021"


@pytest.mark.parametrize("eligible, reduction", [("2025", "2"), ("2027", ""), ("2030", ""), ("", ""), ("20", "3")])
def test_eligibility_sets_the_reduction(eligible, reduction):
    assert preview("tenureEligible", reduction="3", eligible=eligible)["tenureReduction"] == reduction


def test_spring_and_late_fall_hires_start_the_clock_the_next_fall():
    assert preview("hired", hired="2021-01-15")["tenureReview"] == "Spring 2026"
    assert preview("hired", hired="2021-10-01")["tenureReview"] == "Spring 2027"


def test_faculty_off_the_tenure_clock_get_no_review_semesters():
    result = preview("tenureReduction", track="Ineligible", reduction="2", eligible="2024")

    assert result == {"tenureEligible": "2024", "tenureReduction": "2", "interimReview": "", "tenureReview": ""}


def test_reduction_choices_run_from_none_to_five_years():
    assert [choice["label"] for choice in reduction_choices()] == [
        "None", "1 year", "2 years", "3 years", "4 years", "5 years",
    ]
