from datetime import date

from app.lib.dossiers.academic_year import academic_year_label


def test_academic_year_from_fall_date():
    assert academic_year_label(date(2023, 8, 25)) == "2023–24"


def test_academic_year_from_spring_date():
    assert academic_year_label(date(2024, 1, 15)) == "2023–24"


def test_academic_year_from_string():
    assert academic_year_label("2025-08-25") == "2025–26"
