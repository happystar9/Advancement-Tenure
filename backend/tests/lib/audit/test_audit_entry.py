from datetime import datetime, timezone

from app.lib.audit.request_actor import (
    actor_from_people,
    build_audit_entry,
    unknown_actor,
)

WEEKDAY_NOON = datetime(2026, 10, 28, 18, 0, tzinfo=timezone.utc)


def test_actor_from_people_flags_unknown_when_both_ids_are_present():
    faculty = {"id": 3, "firstName": "Laura", "lastName": "Parker", "roleName": "faculty_member"}
    staff = {"id": 4, "firstName": "Leo", "lastName": "Griffith", "roleName": "admin"}
    actor = actor_from_people(
        faculty_id=3,
        staff_id=4,
        role_name="admin",
        faculty=faculty,
        staff=staff,
    )

    assert actor == unknown_actor("admin")


def test_actor_from_people_flags_unknown_when_the_person_cannot_be_loaded():
    actor = actor_from_people(
        faculty_id=99,
        staff_id=None,
        role_name="faculty_member",
        faculty=None,
        staff=None,
    )

    assert actor["personName"] == "Unknown"
    assert actor["isUnusual"] is True


def test_build_audit_entry_builds_a_named_add_row_from_a_summary_function():
    actor = {
        "staffId": None,
        "facultyId": 3,
        "roleId": 1,
        "personName": "Laura Parker",
        "isUnusual": False,
    }
    entry = build_audit_entry(
        actor,
        {
            "action": "add",
            "tableName": "doc",
            "rowId": 14,
            "summary": lambda who: f"{who['personName']} added Cover Letter to dossier.",
        },
        WEEKDAY_NOON,
    )

    assert entry["personName"] == "Laura Parker"
    assert entry["facultyId"] == 3
    assert entry["staffId"] is None
    assert entry["action"] == "add"
    assert entry["tableName"] == "doc"
    assert entry["rowId"] == 14
    assert entry["summary"] == "Laura Parker added Cover Letter to dossier."
    assert entry["isUnusual"] is False


def test_build_audit_entry_keeps_unusual_when_the_actor_is_unknown():
    entry = build_audit_entry(
        unknown_actor(None),
        {
            "action": "view",
            "tableName": "doc",
            "rowId": 1,
            "summary": lambda who: f"{who['personName']} viewed a document.",
        },
        WEEKDAY_NOON,
    )

    assert entry["personName"] == "Unknown"
    assert entry["isUnusual"] is True
    assert entry["unusualReasons"] == ["unknown_actor"]


def test_build_audit_entry_records_masquerade_reason_and_acting_as_details():
    acting_as = {"facultyId": 3, "staffId": None, "roleName": "faculty_member", "personName": "Laura Parker"}
    actor = {"staffId": 4, "facultyId": None, "roleId": 8, "personName": "Leo Griffith", "actingAs": acting_as}
    entry = build_audit_entry(
        actor,
        {"action": "remove", "tableName": "doc", "rowId": 2, "summary": "Removed CV.", "details": {"names": ["CV.pdf"]}},
        WEEKDAY_NOON,
    )

    assert entry["personName"] == "Leo Griffith"
    assert entry["details"] == {"names": ["CV.pdf"], "actingAs": acting_as}
    assert entry["unusualReasons"] == ["masquerading", "removal"]
    assert entry["isUnusual"] is True
