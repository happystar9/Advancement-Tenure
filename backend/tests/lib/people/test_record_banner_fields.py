from app.lib.people.record_fields import custom_banner_values


def test_banner_values_are_listed_only_for_custom_fields():
    values = custom_banner_values(
        {"department", "first_hire_date"},
        {"department": "Biology", "first_hire_date": "2019-08-15", "division": "Humanities"},
    )

    assert values == {"department": "Biology", "hired": "2019-08-15"}


def test_custom_field_banner_never_sent_has_no_value():
    assert custom_banner_values({"division"}, {}) == {"division": None}
