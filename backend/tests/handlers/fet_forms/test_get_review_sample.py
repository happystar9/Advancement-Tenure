import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import get_review_sample as handler
from app.request_view import RequestView

SAMPLE = {"id": "form-c1", "name": "Form C1"}


def request():
    return RequestView(params={"reviewId": "7", "sampleId": "form-c1"}, query={}, body={})


def stub_sample(monkeypatch, role_name):
    monkeypatch.setattr(handler, "acting_from_request", lambda _req: {"role_name": role_name, "faculty_id": 3, "is_admin": role_name == "admin"})
    monkeypatch.setattr(handler, "find_shared_sample", lambda _sample_id: SAMPLE)
    monkeypatch.setattr(handler, "is_review_sample", lambda _sample: True)
    monkeypatch.setattr(handler, "sample_web_url", AsyncMock(return_value="https://example.test/sample"))
    monkeypatch.setattr(handler, "record_sample_view", AsyncMock())


def test_admin_opens_sample_without_a_fet_seat(monkeypatch):
    stub_sample(monkeypatch, "admin")
    seat = AsyncMock()
    monkeypatch.setattr(handler, "require_fet_assignment", seat)
    monkeypatch.setattr(handler, "require_review", AsyncMock(return_value={"id": 7}))

    result = asyncio.run(handler.handle_get_review_sample(request()))

    assert result == {"status": 302, "url": "https://example.test/sample"}
    seat.assert_not_awaited()


def test_fet_member_opens_sample_through_their_seat(monkeypatch):
    stub_sample(monkeypatch, "fet_member")
    seat = AsyncMock(return_value={"review": {"id": 7}})
    monkeypatch.setattr(handler, "require_fet_assignment", seat)

    result = asyncio.run(handler.handle_get_review_sample(request()))

    assert result["status"] == 302
    seat.assert_awaited_once()


def test_other_roles_without_a_seat_are_refused(monkeypatch):
    stub_sample(monkeypatch, "dean")
    monkeypatch.setattr(handler, "require_fet_assignment", AsyncMock(side_effect=HttpError(403, "no")))

    with pytest.raises(HttpError) as failure:
        asyncio.run(handler.handle_get_review_sample(request()))

    assert failure.value.status_code == 403
