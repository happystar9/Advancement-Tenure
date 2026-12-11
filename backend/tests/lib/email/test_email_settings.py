import pytest

from app.errors import ValidationError

from app.lib.email import email_settings as settings


def test_every_setting_has_a_kind_and_a_usable_default():
    assert set(settings.SETTING_DEFAULTS) == set(settings.SETTING_KINDS)

    for key, default in settings.SETTING_DEFAULTS.items():
        assert settings.normalize_setting(key, default) == default


@pytest.mark.parametrize(("key", "raw", "stored"), [
    ("summary_time", "7:05", "07:05"),
    ("fet_heads_up", "30,60, 30", "60, 30"),
    ("observation_week", " 8 ", "8"),
    ("advancement_email_date", "March 1", "03-01"),
    ("advancement_email_date", "mar 1", "03-01"),
    ("advancement_email_date", "3/1", "03-01"),
    ("advancement_email_date", "", ""),
])
def test_normalize_setting_stores_one_consistent_form(key, raw, stored):
    assert settings.normalize_setting(key, raw) == stored


@pytest.mark.parametrize(("key", "raw"), [
    ("summary_time", "25:00"),
    ("summary_time", "seven"),
    ("observation_week", "17"),
    ("overdue_every", "0"),
    ("fri_heads_up", "-2"),
    ("fet_heads_up", ""),
    ("advancement_optin_date", "February 30"),
    ("advancement_optin_date", "Smarch 1"),
    ("not_a_setting", "1"),
])
def test_normalize_setting_refuses_values_the_schedule_cannot_use(key, raw):
    with pytest.raises(ValidationError):
        settings.normalize_setting(key, raw)


def test_effective_settings_parse_overrides_and_fall_back_on_bad_ones():
    values = settings.effective_settings({"summary_time": "06:30", "overdue_every": "nonsense"})

    assert values["summary_time"] == (6, 30)
    assert values["overdue_every"] == 7
    assert values["fet_heads_up"] == [60, 30]
    assert values["advancement_email_date"] is None
