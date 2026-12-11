import asyncio
from unittest.mock import AsyncMock

from app.lib.audit import request_actor as actor_mod
from app.request_view import RequestView


def test_audit_uses_admin_identity_while_masquerading(monkeypatch):
    identity = {
        "facultyId": None,
        "staffId": 4,
        "allowedRoles": ["admin"],
        "faculty": None,
        "staff": {"id": 4, "firstName": "Leo", "lastName": "Griffith", "roleName": "admin"},
    }
    monkeypatch.setattr(actor_mod, "find_role_id_by_name", AsyncMock(return_value=7))
    req = RequestView(
        query={"facultyId": "18", "role": "faculty_member"},
        identity=identity,
    )
    actor = asyncio.run(actor_mod.resolve_request_actor(req))

    assert actor["staffId"] == 4
    assert actor["facultyId"] is None
    assert actor["roleName"] == "admin"
    assert actor["personName"] == "Leo Griffith"


def test_require_dean_does_not_use_a_hardcoded_email():
    import inspect

    from app.lib.fet_teams import validate_fet_team as fet_team_request

    source = inspect.getsource(fet_team_request.require_dean)

    assert "global.division.dean@college.edu" not in source
    assert "A division dean is required" in source


def test_audit_ignores_query_actor_without_a_session(monkeypatch):
    find_staff = AsyncMock(return_value={"id": 9, "firstName": "Forged", "lastName": "Admin"})
    monkeypatch.setattr(actor_mod, "find_staff_by_id", find_staff)
    monkeypatch.setattr(actor_mod, "identity_from_request", lambda _req: None)
    req = RequestView(query={"actorStaffId": "9", "staffId": "9", "role": "admin"})
    actor = asyncio.run(actor_mod.resolve_request_actor(req))

    assert actor["staffId"] is None
    assert actor["personName"] == "Unknown"
    assert actor["isUnusual"] is True
    find_staff.assert_not_called()
