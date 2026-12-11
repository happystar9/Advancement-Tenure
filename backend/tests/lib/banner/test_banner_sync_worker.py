import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from app.lib.banner import banner_sync as worker

# 2026-11-16 06:00 in Denver, an hour after the slot.
NOW = datetime(2026, 11, 16, 13, 0, tzinfo=timezone.utc)
YESTERDAY = NOW - timedelta(days=1)


def _lock(is_locked):
    @asynccontextmanager
    async def lock():
        yield is_locked

    return lock


@pytest.fixture
def fakes(monkeypatch):
    found = {
        "runs": AsyncMock(return_value=YESTERDAY),
        "pull": AsyncMock(return_value={"pulled": 2, "newConflicts": 0, "openConflicts": 0,
                                        "skippedTotal": 0, "termsSaved": 1, "coursesSaved": 2,
                                        "isCoursesKept": False}),
        "audit": AsyncMock(),
    }
    monkeypatch.setattr(worker, "is_banner_configured", lambda: True)
    monkeypatch.setattr(worker, "banner_sync_lock", _lock(True))
    monkeypatch.setattr(worker, "find_last_scheduled_attempt", found["runs"])
    monkeypatch.setattr(worker, "pull_banner", found["pull"])
    monkeypatch.setattr(worker, "record_system_audit", found["audit"])

    return found


def test_a_due_pull_runs_and_is_audited_as_the_schedule(fakes):
    asyncio.run(worker.run_scheduled_banner_sync(NOW))

    fakes["pull"].assert_awaited_once_with(worker.SCHEDULED)
    assert fakes["audit"].await_args.args[0] == "Scheduled Banner sync"
    assert fakes["audit"].await_args.args[1]["summary"].startswith("Banner pull: 2 pulled")


def test_nothing_runs_when_today_was_already_tried(fakes):
    fakes["runs"].return_value = NOW - timedelta(minutes=30)

    assert asyncio.run(worker.run_scheduled_banner_sync(NOW)) is None
    fakes["pull"].assert_not_awaited()


def test_nothing_runs_while_another_pull_holds_the_lock(fakes, monkeypatch):
    monkeypatch.setattr(worker, "banner_sync_lock", _lock(False))

    assert asyncio.run(worker.run_scheduled_banner_sync(NOW)) is None
    fakes["pull"].assert_not_awaited()


def test_nothing_runs_without_banner_settings(fakes, monkeypatch):
    monkeypatch.setattr(worker, "is_banner_configured", lambda: False)

    assert asyncio.run(worker.run_scheduled_banner_sync(NOW)) is None
    fakes["runs"].assert_not_awaited()
