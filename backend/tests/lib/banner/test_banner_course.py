from datetime import date, datetime
from decimal import Decimal

from app.lib.banner.banner_course import course_row, course_rows, to_course

ROW = {
    "BANNER_ID": "00012345",
    "TERM_CODE": "202540",
    "TERM_DESCRIPTION": "Fall 2025",
    "CRN": "40123",
    "START_DATE": datetime(2025, 8, 25),
    "SUBJECT_CODE": "BIOL",
    "COURSE_NUMBER": "1010",
    "SECTION_NUMBER": "001",
    "COURSE_TITLE": "General Biology ",
    "SCHEDULE_TYPE": "LEC",
    "SECTION_STATUS": "A",
    "ENROLLMENT": Decimal("28"),
    "MAX_ENROLLMENT": Decimal("30"),
    "IS_PRIMARY_INSTRUCTOR": "Y",
}


def test_banner_section_maps_to_a_stored_row():
    assert course_row(ROW) == {
        "banner_id": "00012345",
        "term_code": "202540",
        "crn": "40123",
        "term_description": "Fall 2025",
        "start_date": date(2025, 8, 25),
        "subject_code": "BIOL",
        "course_number": "1010",
        "section_number": "001",
        "course_title": "General Biology",
        "schedule_type": "LEC",
        "section_status": "A",
        "enrollment": 28,
        "max_enrollment": 30,
        "is_primary_instructor": True,
    }


def test_stored_row_formats_for_the_courses_list():
    assert to_course(course_row(ROW)) == {
        "id": "202540-40123",
        "termCode": "202540",
        "term": "Fall 2025",
        "crn": "40123",
        "code": "BIOL 1010-001",
        "title": "General Biology",
        "scheduleType": "LEC",
        "sectionStatus": "A",
        "enrollment": 28,
        "maxEnrollment": 30,
        "isPrimaryInstructor": True,
    }


def test_missing_values_stay_empty():
    stored = course_row({"BANNER_ID": "1", "TERM_CODE": "202520", "CRN": "1", "SUBJECT_CODE": "MATH",
                         "COURSE_NUMBER": "1050"})
    course = to_course(stored)

    assert course["term"] == "202520"
    assert course["code"] == "MATH 1050"
    assert course["enrollment"] is None
    assert course["isPrimaryInstructor"] is False


def test_stored_nulls_format_as_empty_text():
    stored = {**course_row(ROW), "term_description": None, "course_title": None, "section_number": None}
    course = to_course(stored)

    assert course["term"] == "202540"
    assert course["title"] == ""
    assert course["code"] == "BIOL 1010"


def test_keeps_one_row_per_person_and_section():
    other_section = {**ROW, "CRN": "40124", "SECTION_NUMBER": "002"}
    co_teacher = {**ROW, "BANNER_ID": "00099999"}

    rows = course_rows([ROW, ROW, other_section, co_teacher], {"00012345", "00099999"})

    assert [(row["banner_id"], row["crn"]) for row in rows] == [
        ("00012345", "40123"),
        ("00012345", "40124"),
        ("00099999", "40123"),
    ]


def test_keeps_only_people_the_pull_sent():
    rows = course_rows([ROW, {**ROW, "BANNER_ID": "00055555"}], {"00012345"})

    assert [row["banner_id"] for row in rows] == ["00012345"]


def test_skips_sections_without_a_term_or_crn():
    assert course_rows([{**ROW, "CRN": None}, {**ROW, "TERM_CODE": " "}], {"00012345"}) == []
