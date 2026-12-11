import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.admin import post_faculty_track as handler
from app.request_view import RequestView


@pytest.fixture
def fakes(monkeypatch):
    set_track = AsyncMock(return_value={"first_name": "Ada", "last_name": "Lovelace", "tenure_status": "On Track"})
    audit = AsyncMock()
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {"staff_id": 2})
    monkeypatch.setattr(handler, "set_custom_track", set_track)
    monkeypatch.setattr(handler, "record_audit", audit)

    return {"set_track": set_track, "audit": audit}


def test_sets_the_track_as_the_acting_admin(fakes):
    body = {"facultyId": 4, "tenureStatus": "Tenured"}
    result = asyncio.run(handler.handle_post_faculty_track(RequestView(body=body)))

    assert result["json"] == {"facultyId": 4, "tenureStatus": "Tenured"}
    fakes["set_track"].assert_awaited_once_with(4, "Tenured", 2)

    entry = fakes["audit"].await_args.args[1]

    assert entry["summary"] == "Set Ada Lovelace's track to Tenured from Banner conflicts"
    assert entry["details"]["from"] == "On Track"


def test_an_unknown_track_is_rejected_before_saving(fakes):
    with pytest.raises(HttpError) as raised:
        asyncio.run(handler.handle_post_faculty_track(RequestView(body={"facultyId": 4, "tenureStatus": "Adjunct"})))

    assert raised.value.status_code == 400
    fakes["set_track"].assert_not_awaited()
