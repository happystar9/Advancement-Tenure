from datetime import date, datetime

from app.lib.banner.banner_fields import column_value, comparable, field_label


def test_blank_values_compare_as_empty_text():
    assert comparable("rank", None) == ""
    assert comparable("rank", "  ") == ""


def test_dates_compare_as_iso_text():
    assert comparable("first_hire_date", date(2019, 8, 19)) == "2019-08-19"
    assert comparable("first_hire_date", datetime(2019, 8, 19, 10, 30)) == "2019-08-19"


def test_email_compares_without_case():
    assert comparable("email", " Ada@Snow.edu ") == "ada@snow.edu"


def test_column_values_turn_text_back_into_dates():
    assert column_value("first_hire_date", "2019-08-19") == date(2019, 8, 19)
    assert column_value("first_hire_date", "") is None
    assert column_value("rank", "Professor") == "Professor"


def test_start_date_is_the_first_hire_date_label():
    assert field_label("first_hire_date") == "Start date"
