from app.lib.admin.storage_audit import compute_discrepancies


def test_returns_empty_arrays_when_everything_is_in_sync():
    report = compute_discrepancies(
        [{"docId": 1, "filePath": "a.txt"}, {"docId": 2, "filePath": "b.txt"}],
        ["a.txt", "b.txt"],
    )

    assert report["missingFiles"] == []
    assert report["orphanFiles"] == []


def test_identifies_db_paths_with_no_matching_disk_file():
    report = compute_discrepancies(
        [{"docId": 1, "filePath": "present.txt"}, {"docId": 2, "filePath": "gone.txt"}],
        ["present.txt"],
    )

    assert report["missingFiles"] == [{"docId": 2, "filePath": "gone.txt"}]
    assert report["orphanFiles"] == []


def test_identifies_disk_files_with_no_matching_db_row():
    report = compute_discrepancies(
        [{"docId": 1, "filePath": "kept.txt"}],
        ["kept.txt", "orphan.bin"],
    )

    assert report["missingFiles"] == []
    assert report["orphanFiles"] == ["orphan.bin"]


def test_handles_both_discrepancy_types_at_once():
    report = compute_discrepancies(
        [{"docId": 10, "filePath": "missing.txt"}, {"docId": 11, "filePath": "ok.txt"}],
        ["ok.txt", "extra.txt"],
    )

    assert report["missingFiles"] == [{"docId": 10, "filePath": "missing.txt"}]
    assert report["orphanFiles"] == ["extra.txt"]
