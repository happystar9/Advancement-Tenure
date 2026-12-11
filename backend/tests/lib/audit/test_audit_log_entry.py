from app.lib.audit.audit_labels import describe_action, detail_rows, humanize_key
from app.lib.audit.audit_log import format_audit_summary, to_audit_log_entry

sample_log = {
    "id": 4,
    "staffId": None,
    "facultyId": 101,
    "personName": "Nathan Reeves",
    "roleName": "department_chair",
    "action": "edit",
    "tableName": "comprehensive_review",
    "rowId": 8,
    "summary": "Nathan Reeves saved Comprehensive Review Form D.",
    "details": None,
    "isUnusual": False,
    "unusualReasons": [],
    "createdAt": "2026-09-18T20:25:00Z",
}


def test_describe_action_uses_friendly_table_names():
    assert describe_action("edit", "comprehensive_review", None) == {
        "verb": "edited",
        "targetLabel": "a comprehensive review",
    }


def test_describe_action_falls_back_to_spaced_table_names():
    assert describe_action("add", "new_thing", None)["targetLabel"] == "new thing"


def test_describe_action_describes_sign_ins_and_page_views():
    assert describe_action("view", "login", {"kind": "login"}) == {"verb": "signed in", "targetLabel": ""}
    assert describe_action("view", "page", {"path": "/home", "tab": "Audit logs"}) == {
        "verb": "opened",
        "targetLabel": "Audit logs",
    }


def test_humanize_key_splits_camel_and_snake_case():
    assert humanize_key("facultyCount") == "Faculty count"
    assert humanize_key("rows_updated") == "Rows updated"
    assert humanize_key("names") == "Files"


def test_detail_rows_formats_values_and_hides_internal_keys():
    rows = detail_rows({
        "names": ["CV.pdf", "Letter.pdf"],
        "isFinal": True,
        "actingAs": {"personName": "Laura Parker"},
        "kind": "tab",
    })

    assert rows == [
        {"label": "Files", "value": "CV.pdf, Letter.pdf"},
        {"label": "Is final", "value": "Yes"},
    ]


def test_format_audit_summary_appends_filenames_missing_from_the_summary():
    assert (
        format_audit_summary("Jane Ashby uploaded 2 files.", {"names": ["Cover Letter.pdf", "CV.pdf"]})
        == "Jane Ashby uploaded 2 files. (Cover Letter.pdf, CV.pdf)"
    )
    assert format_audit_summary("Jane added CV.pdf.", {"names": ["CV.pdf"]}) == "Jane added CV.pdf."


def test_to_audit_log_entry_builds_sentence_parts():
    entry = to_audit_log_entry(sample_log)

    assert entry["actor"] == {
        "name": "Nathan Reeves",
        "roleLabel": "Department Chair",
        "staffId": None,
        "facultyId": 101,
    }
    assert entry["verb"] == "edited"
    assert entry["targetLabel"] == "a comprehensive review"
    assert entry["target"] == {"tableName": "comprehensive_review", "rowId": 8}
    assert entry["actingAs"] is None
    assert entry["reasons"] == []
    assert entry["createdAt"] == "2026-09-18T20:25:00.000Z"


def test_to_audit_log_entry_reads_masquerade_details_and_reasons():
    entry = to_audit_log_entry({
        **sample_log,
        "details": {"actingAs": {"personName": "Laura Parker", "roleName": "faculty_member"}},
        "isUnusual": True,
        "unusualReasons": ["masquerading"],
    })

    assert entry["actingAs"] == {"name": "Laura Parker", "roleLabel": "Faculty Member"}
    assert entry["reasons"] == [{"key": "masquerading", "label": "Masquerading"}]
    assert entry["details"] == []
