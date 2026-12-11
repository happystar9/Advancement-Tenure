from datetime import date, datetime

from app.lib.banner.banner_course import academic_terms_from_rows, banner_term


def term_row(code, description, start, end):
    return {
        "TERM_CODE": code,
        "TERM_DESCRIPTION": description,
        "START_DATE": start,
        "END_DATE": end,
    }


FALL = term_row("202640", "Fall 2026", datetime(2026, 8, 17), datetime(2026, 12, 11))
SPRING = term_row("202720", "Spring 2027", datetime(2027, 1, 11), datetime(2027, 5, 7))


def test_fall_term_uses_its_own_year_as_the_academic_year():
    assert banner_term(FALL) == {
        "academic_year": 2026,
        "term": "fall",
        "term_code": "202640",
        "description": "Fall 2026",
        "starts_on": date(2026, 8, 17),
        "ends_on": date(2026, 12, 11),
    }


def test_spring_term_belongs_to_the_preceding_fall_academic_year():
    term = banner_term(SPRING)

    assert term is not None
    assert term["academic_year"] == 2026
    assert term["term"] == "spring"
    assert term["starts_on"] == date(2027, 1, 11)


def test_summer_and_special_terms_are_skipped():
    assert banner_term(term_row("202730", "Summer 2027", datetime(2027, 5, 17), datetime(2027, 8, 6))) is None
    assert banner_term(term_row("202641", "Fall 2026 Block 2", datetime(2026, 10, 12), datetime(2026, 12, 11))) is None


def test_terms_without_usable_dates_are_skipped():
    assert banner_term(term_row("202640", "Fall 2026", None, datetime(2026, 12, 11))) is None
    assert banner_term(term_row("202640", "Fall 2026", datetime(2026, 12, 11), datetime(2026, 8, 17))) is None


def test_rows_become_one_term_per_semester_sorted_by_start():
    duplicate = term_row("202649", "Fall 2026", datetime(2026, 8, 24), datetime(2026, 12, 18))
    terms = academic_terms_from_rows([SPRING, duplicate, FALL])

    assert [item["term_code"] for item in terms] == ["202640", "202720"]
