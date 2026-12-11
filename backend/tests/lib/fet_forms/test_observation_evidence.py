import pytest

from app.errors import HttpError
from app.lib.fet_forms.form_c import (
    assert_can_attach_evidence,
    parse_criterion_index,
)


@pytest.mark.parametrize("value,form_type,expected", [
    ("0", "c1", 0),
    ("3", "c1", 3),
    (7, "c2", 7),
    (" 4 ", "c3", 4),
    ("2", None, 2),
])
def test_criterion_index_within_the_form_is_accepted(value, form_type, expected):
    assert parse_criterion_index(value, form_type) == expected


@pytest.mark.parametrize("value,form_type", [
    ("4", "c1"),
    ("8", "c2"),
    ("-1", "c1"),
    ("1.5", "c1"),
    ("", "c1"),
    (None, "c1"),
    ("abc", "c1"),
    ("0", "c9"),
])
def test_criterion_index_outside_the_form_is_rejected(value, form_type):
    with pytest.raises(HttpError) as error:
        parse_criterion_index(value, form_type)

    assert error.value.status_code == 400


def test_evidence_can_attach_to_an_online_draft():
    assert_can_attach_evidence({"status": "draft", "source": "form"})


@pytest.mark.parametrize("observation,status_code", [
    ({"status": "submitted", "source": "form"}, 409),
    ({"status": "draft", "source": "file"}, 409),
])
def test_evidence_cannot_attach_to_submitted_or_uploaded_observations(observation, status_code):
    with pytest.raises(HttpError) as error:
        assert_can_attach_evidence(observation)

    assert error.value.status_code == status_code
