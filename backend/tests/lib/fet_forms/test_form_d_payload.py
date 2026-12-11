import pytest

from app.errors import ValidationError
from app.lib.fet_forms.form_d import (
    empty_form_d_payload,
    form_d_submit_error,
    parse_form_d_payload,
)


def complete_form_d():
    payload = empty_form_d_payload(
        {"facultyName": "David Clark", "reviewerName": "Thomas Barnes"}
    )

    payload["header"]["date"] = "2026-03-01"
    payload["header"]["undergoing"] = "Advancement"

    for section in list(payload["criteria"].keys()):
        payload["criteria"][section] = [
            {
                "evidence": "Noted in the dossier",
                "comments": "",
                "impression": "Meets Expectations",
            }
            for _ in payload["criteria"][section]
        ]

    return payload


def test_parse_form_d_payload_accepts_a_valid_draft():
    parsed = parse_form_d_payload({"payload": empty_form_d_payload()})

    assert len(parsed["criteria"]["teaching"]) == 5
    assert len(parsed["criteria"]["service"]) == 4
    assert parsed["criteria"]["teaching"][0]["impression"] == ""


def test_parse_form_d_payload_rejects_an_invalid_impression():
    payload = empty_form_d_payload()
    payload["criteria"]["teaching"][0]["impression"] = "Excellent"

    with pytest.raises(ValidationError, match="^Rating is not valid$"):
        parse_form_d_payload({"payload": payload})


def test_form_d_submit_error_requires_every_impression_and_evidence_before_submit():
    assert form_d_submit_error(empty_form_d_payload()) == (
        "All ratings (Exceeds Expectations, Meets Expectations, Does Not Meet Expectations) are required to submit\n"
        "Evidence is required for every criterion to submit"
    )

    missing_evidence = complete_form_d()
    missing_evidence["criteria"]["teaching"][0]["evidence"] = "   "

    comments_only_optional = complete_form_d()
    comments_only_optional["criteria"]["teaching"][0]["comments"] = ""

    assert form_d_submit_error(missing_evidence) == "Evidence is required for every criterion to submit"
    assert form_d_submit_error(comments_only_optional) is None
    assert form_d_submit_error(complete_form_d()) is None
