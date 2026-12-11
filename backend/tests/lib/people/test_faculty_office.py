from app.repositories.people.faculty_repository import with_acting_role


def test_with_acting_role_overlays_session_capacity():
    viewer = {
        "id": 9,
        "roleName": "faculty_member",
        "officeName": "division_dean",
        "division": "STEM",
    }

    assert with_acting_role(viewer, "division_dean")["roleName"] == "division_dean"
    assert with_acting_role(viewer, None)["roleName"] == "faculty_member"
    assert with_acting_role(None, "division_dean") is None
