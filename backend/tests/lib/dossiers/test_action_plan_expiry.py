from datetime import datetime, timedelta, timezone

from app.lib.dossiers.action_plan import without_expired_action_plans

NOW = datetime(2026, 11, 10, tzinfo=timezone.utc)
CATEGORIES = [
    {"id": 1, "label": "Action Plan for Faculty (Form E)"},
    {"id": 2, "label": "Current curriculum vitae"},
]


def doc(doc_id, category_id, days_old):
    return {"id": doc_id, "categoryId": category_id, "createdAt": NOW - timedelta(days=days_old)}


def kept_ids(docs):
    return [item["id"] for item in without_expired_action_plans(docs, CATEGORIES, NOW)]


def test_keeps_an_action_plan_younger_than_a_year():
    assert kept_ids([doc(10, 1, 364)]) == [10]


def test_drops_an_action_plan_a_year_after_upload():
    assert kept_ids([doc(10, 1, 365), doc(11, 1, 800)]) == []


def test_leaves_other_dossier_files_alone_however_old():
    assert kept_ids([doc(20, 2, 2000)]) == [20]


def test_reads_iso_timestamps_and_naive_datetimes():
    iso = {"id": 30, "categoryId": 1, "createdAt": "2024-01-01T00:00:00Z"}
    naive = {"id": 31, "categoryId": 1, "createdAt": datetime(2026, 10, 1)}

    assert kept_ids([iso, naive]) == [31]
