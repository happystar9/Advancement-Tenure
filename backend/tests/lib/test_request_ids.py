import pytest

from app.errors import HttpError
from app.lib.request_ids import parse_positive_int, require_id


@pytest.mark.parametrize("value, expected", [(7, 7), ("12", 12), ("0", None), (-3, None), ("abc", None), (None, None)])
def test_parse_positive_int(value, expected):
    assert parse_positive_int(value) == expected


def test_require_id_returns_parsed_id():
    assert require_id("42", "review") == 42


@pytest.mark.parametrize("value", ["0", "-1", "abc", None, ""])
def test_require_id_rejects_bad_ids_with_noun(value):
    with pytest.raises(HttpError) as raised:
        require_id(value, "review")

    assert raised.value.status_code == 400
    assert str(raised.value) == "Invalid review id"
