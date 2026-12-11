from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.handlers.table import packet_decision_lock
from app.lib.auth import acting
from tests.handlers.table.packet_fakes import REVIEW


@pytest.fixture
def act_as(monkeypatch):
    def use_role(role_name, *modules):
        def acting_for(_req):
            return {"faculty_id": None, "staff_id": 3, "role_name": role_name, "is_admin": role_name == "admin"}

        monkeypatch.setattr(acting, "acting_from_request", acting_for)
        monkeypatch.setattr(acting, "find_staff_by_id", AsyncMock(return_value={"id": 3, "roleName": role_name, "roleNames": [role_name]}))

        for module in modules:
            monkeypatch.setattr(module, "acting_from_request", acting_for)

    return use_role


@pytest.fixture
def packet_db(monkeypatch):
    def install(handler, *results):
        mocks = SimpleNamespace(
            query=AsyncMock(side_effect=list(results)),
            find_review_form_context=AsyncMock(return_value=REVIEW),
            record_audit=AsyncMock(),
        )

        for name, mock in vars(mocks).items():
            monkeypatch.setattr(handler, name, mock)

        return mocks

    return install


@pytest.fixture(autouse=True)
def no_decision_calendar(monkeypatch):
    """Packet decision checks read the academic calendar; tests that need one set their own."""
    monkeypatch.setattr(packet_decision_lock, "load_academic_semesters", AsyncMock(return_value=[]))
