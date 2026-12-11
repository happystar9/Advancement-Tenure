import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.fet_teams import team_review_choice as choice

OPEN_REVIEW = {"id": 40, "facultyId": 12, "reviewType": "tenure", "hasFet": False}


def resolve(monkeypatch, open_review, review_id=None):
    monkeypatch.setattr(choice, "find_open_fet_review", AsyncMock(return_value=open_review))

    return asyncio.run(choice.resolve_create_review_id({"reviewId": review_id}, 12))


def test_joins_the_open_review_without_a_team(monkeypatch):
    assert resolve(monkeypatch, OPEN_REVIEW, review_id=40) == 40


def test_finds_the_open_review_when_none_is_sent(monkeypatch):
    assert resolve(monkeypatch, OPEN_REVIEW) == 40


def test_starts_a_new_review_when_the_last_one_is_over(monkeypatch):
    assert resolve(monkeypatch, None) is None


def test_rejects_a_review_id_once_that_review_is_over(monkeypatch):
    with pytest.raises(HttpError) as error:
        resolve(monkeypatch, None, review_id=40)

    assert error.value.status_code == 409


def test_rejects_a_review_id_that_is_not_the_open_review(monkeypatch):
    with pytest.raises(HttpError) as error:
        resolve(monkeypatch, OPEN_REVIEW, review_id=99)

    assert error.value.status_code == 409


def test_rejects_an_open_review_that_already_has_a_team(monkeypatch):
    with pytest.raises(HttpError) as error:
        resolve(monkeypatch, {**OPEN_REVIEW, "hasFet": True}, review_id=40)

    assert error.value.status_code == 409


def test_rejects_a_forwarded_review_sent_by_id(monkeypatch):
    with pytest.raises(HttpError) as error:
        resolve(monkeypatch, {**OPEN_REVIEW, "isForwarded": True}, review_id=40)

    assert error.value.status_code == 409


def test_rejects_a_forwarded_review_found_by_the_server(monkeypatch):
    with pytest.raises(HttpError) as error:
        resolve(monkeypatch, {**OPEN_REVIEW, "isForwarded": True})

    assert error.value.status_code == 409


ADMIN = {"isStaff": True, "isGlobal": True}
DEAN = {"roleName": "division_dean"}
EXISTING = {"reviewType": "tenure"}


def test_admin_changes_the_review_type():
    assert choice.patch_review_type({"reviewType": "Advancement + Tenure"}, ADMIN, EXISTING) == "advancement_+_tenure"


def test_dean_keeps_the_review_type():
    assert choice.patch_review_type({"reviewType": "advancement"}, DEAN, EXISTING) == "tenure"


def test_admin_without_a_type_keeps_the_review_type():
    assert choice.patch_review_type({}, ADMIN, EXISTING) == "tenure"


def test_admin_cannot_pick_an_unknown_type():
    with pytest.raises(HttpError) as error:
        choice.patch_review_type({"reviewType": "annual"}, ADMIN, EXISTING)

    assert error.value.status_code == 400
