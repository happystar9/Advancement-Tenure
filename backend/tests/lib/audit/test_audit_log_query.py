from datetime import datetime, timezone

from app.lib.audit.audit_log import (
    build_audit_log_where,
    parse_audit_log_filters,
    summary_windows,
)


def test_parse_audit_log_filters_defaults_to_the_activity_tab():
    filters = parse_audit_log_filters({})

    assert filters["tab"] == "activity"
    assert filters["offset"] == 0
    assert filters["isUnusualOnly"] is False


def test_parse_audit_log_filters_ignores_unknown_actions_and_areas():
    filters = parse_audit_log_filters({"action": "drop", "area": "nope", "from": "not-a-date"})

    assert filters["action"] == ""
    assert filters["area"] == ""
    assert filters["from"] is None


def test_build_audit_log_where_splits_activity_and_access_tabs():
    activity_where, _ = build_audit_log_where(parse_audit_log_filters({"tab": "activity"}))
    access_where, _ = build_audit_log_where(parse_audit_log_filters({"tab": "access"}))

    assert activity_where == "audit_logs.action <> 'view'"
    assert access_where == "audit_logs.action = 'view'"


def test_build_audit_log_where_numbers_parameters_in_order():
    where, params = build_audit_log_where(
        parse_audit_log_filters({
            "search": "Leo",
            "action": "remove",
            "area": "dossiers",
            "unusual": "true",
        })
    )

    assert where == (
        "audit_logs.action <> 'view'"
        " AND audit_logs.person_name ILIKE $1"
        " AND audit_logs.action = $2"
        " AND audit_logs.table_name = ANY($3)"
        " AND audit_logs.is_unusual"
    )
    assert params == ["%Leo%", "remove", ["dossier", "dossier_folder", "dossier_doc", "doc"]]


def test_build_audit_log_where_escapes_like_wildcards_in_the_search():
    _, params = build_audit_log_where(parse_audit_log_filters({"search": "50%_off"}))

    assert params == ["%50\\%\\_off%"]


def test_build_audit_log_where_includes_the_whole_to_day_in_mountain_time():
    _, params = build_audit_log_where(
        parse_audit_log_filters({"from": "2026-10-01", "to": "2026-10-28"})
    )

    assert params[0].astimezone(timezone.utc) == datetime(2026, 10, 1, 6, 0, tzinfo=timezone.utc)
    assert params[1].astimezone(timezone.utc) == datetime(2026, 10, 29, 6, 0, tzinfo=timezone.utc)


def test_build_audit_log_where_filters_one_record():
    where, params = build_audit_log_where(
        parse_audit_log_filters({"tableName": "review", "rowId": "7"})
    )

    assert where.endswith("audit_logs.table_name = $1 AND audit_logs.row_id = $2")
    assert params == ["review", 7]


def test_build_audit_log_where_filters_by_one_unusual_reason():
    where, params = build_audit_log_where(parse_audit_log_filters({"reason": "masquerading"}))

    assert where.endswith("$1 = ANY(audit_logs.unusual_reasons)")
    assert params == ["masquerading"]


def test_parse_audit_log_filters_ignores_unknown_and_legacy_reasons():
    assert parse_audit_log_filters({"reason": "unusual"})["reason"] == ""
    assert parse_audit_log_filters({"reason": "nope"})["reason"] == ""


def test_summary_windows_start_at_mountain_midnight():
    windows = summary_windows(datetime(2026, 10, 28, 3, 0, tzinfo=timezone.utc))

    assert windows["today"].astimezone(timezone.utc) == datetime(2026, 10, 27, 6, 0, tzinfo=timezone.utc)
    assert windows["week"].astimezone(timezone.utc) == datetime(2026, 10, 21, 6, 0, tzinfo=timezone.utc)
