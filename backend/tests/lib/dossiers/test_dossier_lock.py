import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.dossiers import dossier_permissions as dossier_lock
from app.lib.dossiers.dossier_permissions import review_for_dossier


def review(dossier_id, date_due):
    return {"dossier_id": dossier_id, "date_due": date_due}


def use_dossier(monkeypatch, aa_status):
    monkeypatch.setattr(
        dossier_lock,
        "ensure_current_dossier",
        AsyncMock(return_value={"id": 9, "aaStatus": aa_status}),
    )


def test_review_for_dossier_picks_the_review_on_that_dossier():
    reviews = [review(4, "2025-05-09"), review(9, "2023-05-09")]

    assert review_for_dossier(reviews, 9) == reviews[1]
    assert review_for_dossier(reviews, 7) is None


def test_unsubmitted_dossier_stays_open_after_its_due_date(monkeypatch):
    use_dossier(monkeypatch, None)

    asyncio.run(dossier_lock.require_unlocked_dossier(50))


def test_dossier_waiting_for_academic_affairs_is_locked_for_faculty(monkeypatch):
    use_dossier(monkeypatch, "pending")

    with pytest.raises(HttpError) as raised:
        asyncio.run(dossier_lock.require_unlocked_dossier(50))

    assert raised.value.status_code == 409


def test_dossier_approved_by_academic_affairs_is_locked_for_faculty(monkeypatch):
    use_dossier(monkeypatch, "approved")

    with pytest.raises(HttpError) as raised:
        asyncio.run(dossier_lock.require_unlocked_dossier(50))

    assert raised.value.status_code == 409


def test_returned_dossier_reopens_for_faculty(monkeypatch):
    use_dossier(monkeypatch, "returned")

    asyncio.run(dossier_lock.require_unlocked_dossier(50))


def test_admin_is_never_locked_out(monkeypatch):
    monkeypatch.setattr(dossier_lock, "acting_from_request", lambda req: {"role_name": "admin", "is_admin": True})
    use_dossier(monkeypatch, "approved")

    assert asyncio.run(dossier_lock.require_unlocked_dossier(50, req=object())) is None
