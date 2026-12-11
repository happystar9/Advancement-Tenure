from datetime import datetime, timezone

from app.lib.dossiers.copy_rules import copyable_category_ids
from app.lib.dossiers.dossier_uploads import (
    file_modified_values,
    parse_file_modified_at,
)


def test_parses_epoch_milliseconds_and_ignores_blanks():
    parsed = parse_file_modified_at("1600000000000")

    assert parsed == datetime.fromtimestamp(1600000000, tz=timezone.utc)
    assert parse_file_modified_at("") is None
    assert parse_file_modified_at(None) is None


def test_pairs_modified_times_with_each_file():
    times = file_modified_values(["1000", None], 3)

    assert times[0] == datetime.fromtimestamp(1, tz=timezone.utc)
    assert times[1] is None
    assert times[2] is None


def test_continue_copies_only_faculty_categories():
    folders = [{"categoryId": 8, "label": "Service to Snow"}]
    docs = [
        {"categoryId": 3, "label": "Annual Reviews"},
        {"categoryId": 22, "label": "Other", "isSample": True},
        {"categoryId": 6, "label": "Cover letter"},
    ]

    assert copyable_category_ids(folders, docs) == [8, 6]
