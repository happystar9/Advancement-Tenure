from unittest.mock import AsyncMock

import pytest

from app.handlers.admin import review_access_handlers as handler
from app.request_view import RequestView
from tests.handler_result import run_handler


@pytest.fixture
def fakes(monkeypatch):
    closed = {
        4: [{"fac_id": 1}, {"fac_id": 2}],
        5: [],
        6: [{"fac_id": 3}],
    }

    async def close_open_team_windows(review_id):
        if review_id == 9:
            raise RuntimeError("database went away")

        return closed.get(review_id, [])

    audit = AsyncMock()
    monkeypatch.setattr(handler, "require_acting_admin", lambda _req: None)
    monkeypatch.setattr(handler, "close_open_team_windows", close_open_team_windows)
    monkeypatch.setattr(handler, "record_audit", audit)

    return audit


def revoke(body):
    return run_handler(handler.handle_post_review_access_revoke_bulk(RequestView(body=body)))


def test_revokes_every_selected_review_and_counts_members(fakes):
    result = revoke({"reviewIds": [4, 5, 6]})

    assert result["status"] == 200
    assert result["json"] == {"reviewCount": 2, "memberCount": 3, "failedReviewIds": []}
    details = fakes.await_args.args[1]["details"]
    assert details["reviewIds"] == [4, 6]
    assert details["memberCount"] == 3


def test_one_failing_review_does_not_stop_the_rest(fakes):
    result = revoke({"reviewIds": [9, 4]})

    assert result["json"]["reviewCount"] == 1
    assert result["json"]["failedReviewIds"] == [9]
    assert fakes.await_args.args[1]["details"]["failedReviewIds"] == [9]


@pytest.mark.parametrize("body", [{}, {"reviewIds": []}, {"reviewIds": "4"}, {"reviewIds": list(range(1, 502))}])
def test_rejects_empty_or_oversized_requests(fakes, body):
    result = revoke(body)

    assert result["status"] == 400
    fakes.assert_not_awaited()


def test_requires_an_admin(monkeypatch):
    def refuse(_req):
        raise PermissionError("admins only")

    monkeypatch.setattr(handler, "require_acting_admin", refuse)

    with pytest.raises(PermissionError):
        revoke({"reviewIds": [4]})
