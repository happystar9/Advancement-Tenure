import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError, ValidationError
from app.handlers.email import email_settings_handlers as handler
from app.request_view import RequestView


@pytest.fixture
def fakes(monkeypatch):
    found = {
        "identity": {"email": "Dana@Example.edu", "staffId": 4},
        "find_delivery": AsyncMock(return_value="immediate"),
        "save_delivery": AsyncMock(),
        "find_setting_overrides": AsyncMock(return_value={"summary_time": "06:30"}),
        "save_setting": AsyncMock(),
        "record_audit": AsyncMock(),
    }
    monkeypatch.setattr(handler, "identity_from_request", lambda _req: found["identity"])
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: found["identity"])

    for name in ["find_delivery", "save_delivery", "find_setting_overrides", "save_setting", "record_audit"]:
        monkeypatch.setattr(handler, name, found[name])

    return found


def run(handle, body=None):
    return asyncio.run(handle(RequestView(params={}, body=body)))


def test_people_see_and_change_their_own_delivery(fakes):
    assert run(handler.handle_get_my_email_preference)["json"] == {"email": "dana@example.edu", "delivery": "immediate"}

    result = run(handler.handle_put_my_email_preference, {"delivery": "summary"})

    fakes["save_delivery"].assert_awaited_once_with("dana@example.edu", "summary")
    assert result["json"]["delivery"] == "summary"
    fakes["record_audit"].assert_awaited_once()


def test_unknown_delivery_is_refused(fakes):
    with pytest.raises(HttpError) as raised:
        run(handler.handle_put_my_email_preference, {"delivery": "never"})

    assert raised.value.status_code == 400
    fakes["save_delivery"].assert_not_awaited()


def test_settings_page_lists_every_setting_with_stored_values(fakes):
    payload = run(handler.handle_get_email_settings)["json"]
    by_key = {item["key"]: item for item in payload["settings"]}

    assert by_key["summary_time"]["value"] == "06:30"
    assert by_key["summary_time"]["default"] == "07:00"
    assert by_key["overdue_every"]["value"] == "7"
    assert by_key["summary_time"]["label"] == "Daily summary send time"


def test_saving_stores_only_what_changed_and_audits_it(fakes):
    run(handler.handle_put_email_settings, {"settings": {"summary_time": "6:30", "overdue_every": "14", "fri_heads_up": "14"}})

    fakes["save_setting"].assert_awaited_once_with("overdue_every", "14", 4)
    assert "Overdue reminders repeat" in fakes["record_audit"].await_args.args[1]["summary"]({"personName": "Amy"})


def test_a_bad_value_names_the_setting_and_saves_nothing(fakes):
    with pytest.raises(ValidationError) as raised:
        run(handler.handle_put_email_settings, {"settings": {"overdue_every": "7", "summary_time": "25:00"}})

    assert str(raised.value).startswith("Daily summary send time:")
    fakes["save_setting"].assert_not_awaited()
