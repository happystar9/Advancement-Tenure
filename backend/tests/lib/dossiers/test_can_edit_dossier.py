from app.lib.dossiers import dossier_permissions
from app.lib.dossiers.dossier_permissions import can_edit_dossier, dossier_edit_flags


def test_lets_the_owning_faculty_member_edit_their_dossier():
    assert can_edit_dossier("faculty_member", 2, 2) is True
    assert can_edit_dossier("division_dean", "9", 9) is True


def test_lets_an_admin_edit_any_dossier():
    assert can_edit_dossier("admin", None, 4) is True


def test_blocks_other_faculty_from_editing_someone_else():
    assert can_edit_dossier("division_dean", 9, 4) is False
    assert can_edit_dossier("faculty_member", "", 4) is False
    assert can_edit_dossier("department_chair", None, 4) is False


def acting(monkeypatch, role_name, faculty_id):
    monkeypatch.setattr(
        dossier_permissions,
        "acting_from_request",
        lambda _req: {"role_name": role_name, "faculty_id": faculty_id, "is_admin": role_name == "admin"},
    )


def test_owner_can_add_until_academic_affairs_holds_the_dossier(monkeypatch):
    acting(monkeypatch, "faculty_member", 4)

    assert dossier_edit_flags(None, 4, None) == {"canEdit": True, "canAdd": True}
    assert dossier_edit_flags(None, 4, "returned") == {"canEdit": True, "canAdd": True}
    assert dossier_edit_flags(None, 4, "pending") == {"canEdit": True, "canAdd": False}
    assert dossier_edit_flags(None, 4, "approved") == {"canEdit": True, "canAdd": False}


def test_admin_can_add_to_a_locked_dossier(monkeypatch):
    acting(monkeypatch, "admin", None)

    assert dossier_edit_flags(None, 4, "approved") == {"canEdit": True, "canAdd": True}


def test_other_viewers_cannot_add(monkeypatch):
    acting(monkeypatch, "department_chair", 9)

    assert dossier_edit_flags(None, 4, None) == {"canEdit": False, "canAdd": False}
