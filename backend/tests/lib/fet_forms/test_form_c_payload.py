import pytest

from app.errors import ValidationError
from app.lib.fet_forms.form_c import (
    empty_form_c_payload,
    form_c_submit_error,
    parse_form_c_payload,
    parse_required_form_type,
)


def complete_form_c(form_type="c1"):
    payload = empty_form_c_payload({"facultyName": "David Clark", "formType": form_type})

    payload["courseObserved"] = "MATH 1050"
    payload["date"] = "2026-10-14"
    payload["criteria"] = [
        {**item, "moments": "Observed during class", "rating": "Meets Expectations"}
        for item in payload["criteria"]
    ]

    if form_type != "c2":
        payload["strengths"] = "Clear explanations"
        payload["questions"] = "How is late work handled?"
        payload["suggestions"] = "Add more formative checks"

    return payload


def test_parse_form_c_payload_accepts_a_valid_draft():
    parsed = parse_form_c_payload({"payload": empty_form_c_payload()})

    assert parsed["formType"] == "c1"
    assert len(parsed["criteria"]) == 4
    assert parsed["criteria"][0]["rating"] == ""


def test_parse_form_c_payload_accepts_c2_and_c3_criteria_counts():
    parsed_c2 = parse_form_c_payload({"payload": empty_form_c_payload({"formType": "c2"})})
    parsed_c3 = parse_form_c_payload({"payload": empty_form_c_payload({"formType": "c3"})})

    assert parsed_c2["formType"] == "c2"
    assert len(parsed_c2["criteria"]) == 8
    assert parsed_c3["formType"] == "c3"
    assert len(parsed_c3["criteria"]) == 5


def test_parse_form_c_payload_rejects_an_invalid_rating():
    payload = empty_form_c_payload()
    payload["criteria"][0]["rating"] = "Excellent"

    with pytest.raises(ValidationError, match="^Rating is not valid$"):
        parse_form_c_payload({"payload": payload})


def test_parse_form_c_payload_rejects_invalid_form_type_and_wrong_count():
    payload = empty_form_c_payload({"formType": "c1"})
    payload["formType"] = "c9"

    with pytest.raises(ValidationError, match="^Form type is not valid$"):
        parse_form_c_payload({"payload": payload})

    wrong_count = empty_form_c_payload({"formType": "c2"})
    wrong_count["criteria"] = wrong_count["criteria"][:4]

    with pytest.raises(ValidationError, match="^Criteria count does not match the form type$"):
        parse_form_c_payload({"payload": wrong_count})


def test_form_c_submit_error_requires_course_date_ratings_and_evidence_before_submit():
    empty = form_c_submit_error(empty_form_c_payload())

    assert empty == (
        "Course observed is required to submit\n"
        "Observation date is required to submit\n"
        "All ratings are required to submit\n"
        "Evidence is required for every criterion to submit\n"
        "Strengths, questions, and suggestions are required to submit"
    )

    missing_date = complete_form_c()
    missing_date["date"] = ""

    missing_moments = complete_form_c()
    missing_moments["criteria"][0]["moments"] = "   "

    missing_prompts = complete_form_c()
    missing_prompts["strengths"] = ""

    comments_only_optional = complete_form_c()
    comments_only_optional["criteria"][0]["comments"] = ""
    comments_only_optional["additionalComments"] = ""

    c2_without_prompts = complete_form_c("c2")
    c2_without_prompts["strengths"] = ""
    c2_without_prompts["additionalComments"] = ""

    assert form_c_submit_error(missing_date) == "Observation date is required to submit"
    assert form_c_submit_error(missing_moments) == "Evidence is required for every criterion to submit"
    assert form_c_submit_error(missing_prompts) == (
        "Strengths, questions, and suggestions are required to submit"
    )
    assert form_c_submit_error(comments_only_optional) is None
    assert form_c_submit_error(complete_form_c()) is None
    assert form_c_submit_error(c2_without_prompts) is None


def test_parse_required_form_type_rejects_missing_values():
    assert parse_required_form_type("c2") == "c2"
    assert parse_required_form_type("") is None
    assert parse_required_form_type("c9") is None
