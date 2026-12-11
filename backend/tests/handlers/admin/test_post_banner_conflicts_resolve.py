import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.admin import banner_conflicts_handlers as handler
from app.request_view import RequestView


@pytest.fixture
def fakes(monkeypatch):
    calls = []

    async def resolve_conflict(conflict_id, choice, staff_id, track=None):
        if conflict_id == 9:
            raise HttpError(409, "Another faculty member already has that email")

        calls.append((conflict_id, choice, staff_id) if track is None else (conflict_id, choice, staff_id, track))

    audit = AsyncMock()
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {"staff_id": 2})
    monkeypatch.setattr(handler, "resolve_conflict", resolve_conflict)
    monkeypatch.setattr(handler, "record_audit", audit)

    return {"calls": calls, "audit": audit}


def resolve(body):
    return asyncio.run(handler.handle_post_banner_conflicts_resolve(RequestView(body=body)))


def test_resolves_each_conflict_as_the_acting_admin(fakes):
    result = resolve({"ids": [4, 5], "choice": "keep_ours"})

    assert result["json"] == {"resolvedIds": [4, 5], "failed": []}
    assert fakes["calls"] == [(4, "keep_ours", 2), (5, "keep_ours", 2)]
    assert fakes["audit"].await_args.args[1]["details"]["conflictIds"] == [4, 5]


def test_one_failure_does_not_stop_the_rest(fakes):
    result = resolve({"ids": [9, 4], "choice": "use_banner"})

    assert result["json"]["resolvedIds"] == [4]
    assert result["json"]["failed"] == [{"id": 9, "error": "Another faculty member already has that email"}]


def test_nothing_resolved_writes_no_audit(fakes):
    resolve({"ids": [9], "choice": "use_banner"})

    fakes["audit"].assert_not_awaited()


def test_rejects_a_bad_body(fakes):
    with pytest.raises(HttpError):
        resolve({"ids": [], "choice": "use_banner"})


def test_add_passes_the_chosen_track_for_each_person(fakes):
    resolve({"ids": [4, 5], "choice": "add", "tracks": {"4": "Tenured"}})

    assert fakes["calls"] == [(4, "add", 2, "Tenured"), (5, "add", 2)]
    assert fakes["audit"].await_args.args[1]["details"]["tracks"] == {"4": "Tenured"}


def test_rejects_an_unknown_track(fakes):
    with pytest.raises(HttpError):
        resolve({"ids": [4], "choice": "add", "tracks": {"4": "Adjunct"}})

    assert fakes["calls"] == []
