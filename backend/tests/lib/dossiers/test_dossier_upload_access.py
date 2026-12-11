import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.lib.dossiers import dossier_permissions
from app.lib.dossiers.dossier_permissions import require_dossier_upload
from app.request_view import RequestView

FACULTY_ID = 12
OTHER_ID = 40


def stub_acting(monkeypatch, role_name, faculty_id, can_add_action_plan=False, aa_status=None):
    acting = {"faculty_id": faculty_id, "role_name": role_name, "is_admin": role_name == "admin"}

    monkeypatch.setattr(dossier_permissions, "acting_from_request", lambda _req: acting)
    monkeypatch.setattr(dossier_permissions, "can_add_action_plan", AsyncMock(return_value=can_add_action_plan))
    monkeypatch.setattr(
        dossier_permissions,
        "ensure_current_dossier",
        AsyncMock(return_value={"aaStatus": aa_status}),
    )


def check(faculty_id=str(FACULTY_ID)):
    return asyncio.run(require_dossier_upload(RequestView(params={"facultyId": faculty_id})))


def status_of_refusal():
    with pytest.raises(HttpError) as error:
        check()

    return error.value.status_code


def test_owner_may_start_an_upload(monkeypatch):
    stub_acting(monkeypatch, "faculty_member", FACULTY_ID)

    check()


def test_admin_may_start_an_upload(monkeypatch):
    stub_acting(monkeypatch, "admin", None)

    check()


def test_chair_who_may_add_an_action_plan_may_start_an_upload(monkeypatch):
    stub_acting(monkeypatch, "department_chair", OTHER_ID, can_add_action_plan=True)

    check()


def test_other_faculty_are_refused_before_the_upload_is_read(monkeypatch):
    stub_acting(monkeypatch, "faculty_member", OTHER_ID)

    assert status_of_refusal() == 403


def test_owner_is_refused_once_academic_affairs_holds_the_dossier(monkeypatch):
    stub_acting(monkeypatch, "faculty_member", FACULTY_ID, aa_status="in_review")
    monkeypatch.setattr(dossier_permissions, "is_aa_locked", lambda status: status == "in_review")

    assert status_of_refusal() == 409


def test_invalid_faculty_id_is_refused(monkeypatch):
    stub_acting(monkeypatch, "admin", None)

    with pytest.raises(HttpError) as error:
        check("abc")

    assert error.value.status_code == 400
