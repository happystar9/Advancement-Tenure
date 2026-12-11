import asyncio
from datetime import date
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.admin import missing_rank_handlers
from app.request_view import RequestView


@pytest.fixture
def fakes(monkeypatch):
    set_rank = AsyncMock()
    audit = AsyncMock()
    monkeypatch.setattr(missing_rank_handlers, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(missing_rank_handlers, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(missing_rank_handlers, "acting_from_request", lambda _req: {"staff_id": 2})
    monkeypatch.setattr(missing_rank_handlers, "set_custom_rank", set_rank)
    monkeypatch.setattr(missing_rank_handlers, "record_audit", audit)
    monkeypatch.setattr(missing_rank_handlers, "find_missing_rank_faculty", AsyncMock(return_value=[
        {"id": 4, "first_name": "Ada", "last_name": "Lovelace", "offices": [], "banner_job_title": "Professor, Dean"},
    ]))

    return {"set_rank": set_rank, "audit": audit}


def test_lists_people_with_rank_choices(fakes):
    result = asyncio.run(missing_rank_handlers.handle_get_missing_rank(RequestView()))

    assert result["json"]["people"][0]["bannerJobTitle"] == "Professor, Dean"
    assert "Associate Professor" in result["json"]["rankChoices"]


def test_sets_the_rank_as_the_acting_admin(fakes):
    body = {"facultyId": 4, "rank": "Professor", "rankStartedOn": "2020-08-17"}
    result = asyncio.run(missing_rank_handlers.handle_post_missing_rank(RequestView(body=body)))

    assert result["json"] == {"facultyId": 4, "rank": "Professor", "rankStartedOn": "2020-08-17"}
    fakes["set_rank"].assert_awaited_once_with(4, "Professor", date(2020, 8, 17), 2)
    assert fakes["audit"].await_args.args[1]["rowId"] == 4


def test_a_missing_start_date_is_rejected_before_saving(fakes):
    with pytest.raises(HttpError) as raised:
        asyncio.run(missing_rank_handlers.handle_post_missing_rank(RequestView(body={"facultyId": 4, "rank": "Professor"})))

    assert raised.value.status_code == 400
    fakes["set_rank"].assert_not_awaited()
