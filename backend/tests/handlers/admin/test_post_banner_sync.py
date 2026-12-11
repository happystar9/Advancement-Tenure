import asyncio
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.admin import post_banner_sync as handler
from app.request_view import RequestView

RESULT = {"pulled": 2, "newConflicts": 1, "openConflicts": 3, "skippedTotal": 0,
          "termsSaved": 1, "coursesSaved": 4, "isCoursesKept": False}


def _lock(is_locked):
    @asynccontextmanager
    async def lock():
        yield is_locked

    return lock


@pytest.fixture
def fakes(monkeypatch):
    found = {"pull": AsyncMock(return_value=RESULT), "audit": AsyncMock()}
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(handler, "banner_sync_lock", _lock(True))
    monkeypatch.setattr(handler, "pull_banner", found["pull"])
    monkeypatch.setattr(handler, "record_audit", found["audit"])

    return found


def test_the_button_runs_a_manual_pull_and_audits_it(fakes):
    result = asyncio.run(handler.handle_post_banner_sync(RequestView()))

    assert result["json"] == RESULT
    fakes["pull"].assert_awaited_once_with("manual")
    assert fakes["audit"].await_args.args[1]["summary"].startswith("Banner pull: 2 pulled, 1 new conflicts")


def test_the_button_refuses_while_another_pull_runs(fakes, monkeypatch):
    monkeypatch.setattr(handler, "banner_sync_lock", _lock(False))

    with pytest.raises(HttpError) as raised:
        asyncio.run(handler.handle_post_banner_sync(RequestView()))

    assert raised.value.status_code == 409
    fakes["pull"].assert_not_awaited()
