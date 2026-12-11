from types import SimpleNamespace

from app.repositories.row_values import number_or_0, prop


def test_prop_reads_dict_keys_and_object_attributes():
    assert prop({"id": 4}, "id") == 4
    assert prop(SimpleNamespace(id=5), "id") == 5
    assert prop({}, "id") is None
    assert prop(SimpleNamespace(), "id") is None
    assert prop(None, "id") is None


def test_number_or_0_turns_blank_and_bad_values_into_zero():
    assert number_or_0(None) == 0
    assert number_or_0(False) == 0
    assert number_or_0("") == 0
    assert number_or_0("abc") == 0
    assert number_or_0(float("nan")) == 0
    assert number_or_0([1]) == 0


def test_number_or_0_keeps_real_numbers():
    assert number_or_0(True) == 1.0
    assert number_or_0("3") == 3.0
    assert number_or_0(2.5) == 2.5
