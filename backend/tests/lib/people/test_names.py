from app.lib.people.names import full_name


def test_full_name_joins_first_and_last():
    assert full_name("Ada", "Lovelace") == "Ada Lovelace"


def test_full_name_skips_a_missing_part():
    assert full_name(None, "Lovelace") == "Lovelace"


def test_full_name_uses_the_fallback_when_both_are_missing():
    assert full_name(None, "") == ""
    assert full_name(None, None, "Unknown") == "Unknown"
