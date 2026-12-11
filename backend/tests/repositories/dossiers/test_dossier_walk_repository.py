from datetime import date

from app.repositories.dossiers.dossier_walk_repository import to_review


def _row(**overrides):
    row = {
        "id": 31,
        "dossier_id": 9,
        "type": "annual",
        "target_rank": None,
        "date_started": date(2024, 9, 8),
        "date_due": date(2025, 4, 1),
    }

    return {**row, **overrides}


def test_review_carries_its_dossier_id():
    review = to_review(_row(), is_current=False)

    assert review["dossierId"] == 9
    assert review["isCurrent"] is False


def test_review_formats_dates_as_iso_days():
    review = to_review(_row(), is_current=True)

    assert review["dateStarted"] == "2024-09-08"
    assert review["dateDue"] == "2025-04-01"
