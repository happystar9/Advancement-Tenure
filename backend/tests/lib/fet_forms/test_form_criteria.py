import pytest
from pydantic import BaseModel

from app.errors import ValidationError
from app.lib.fet_forms.form_criteria import as_string, parse_rated_criterion
from app.lib.fet_forms.form_c import parse_criterion as parse_form_c_criterion
from app.lib.fet_forms.form_d import parse_criterion as parse_form_d_criterion


class Criterion(BaseModel):
    notes: str = ""
    grade: str = ""


def parse(value):
    return parse_rated_criterion(value, Criterion, "grade", ("notes",), {"A", "B"})


def test_as_string_keeps_strings_and_blanks_everything_else():
    assert as_string("text") == "text"
    assert as_string(None) == ""
    assert as_string(4) == ""


def test_rated_criterion_keeps_text_fields_and_the_rating():
    assert parse({"notes": "fine", "grade": "A", "extra": "x"}) == {"notes": "fine", "grade": "A"}
    assert parse({"notes": 3, "grade": "B"}) == {"notes": "", "grade": "B"}


def test_rated_criterion_rejects_non_objects_and_unknown_ratings():
    with pytest.raises(ValidationError, match="Each criterion must be an object"):
        parse(["A"])

    with pytest.raises(ValidationError, match="Rating is not valid"):
        parse({"notes": "fine", "grade": "C"})


def test_form_c_and_d_criteria_use_their_own_fields():
    form_c = parse_form_c_criterion({"moments": "m", "comments": "c", "rating": "Meets Expectations"})
    form_d = parse_form_d_criterion({"evidence": "e", "comments": "c", "impression": "Meets Expectations"})

    assert form_c == {"moments": "m", "comments": "c", "rating": "Meets Expectations"}
    assert form_d == {"evidence": "e", "comments": "c", "impression": "Meets Expectations"}
