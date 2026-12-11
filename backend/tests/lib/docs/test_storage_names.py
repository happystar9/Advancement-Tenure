from datetime import date

from app.lib.docs.storage_location import (
    SYNOPSIS,
    current_dossier_folder,
    dossiers_folder,
    numbered_person_folder,
    random_folder_number,
    relocated_dossier_path,
    review_folder_name,
    review_root_folder,
    review_section_folder,
    sanitize_filename,
)


def test_sanitize_filename_keeps_the_original_name():
    assert sanitize_filename(r"C:\docs\Course Syllabus.PDF") == "Course Syllabus.pdf"


def test_sanitize_filename_replaces_characters_sharepoint_rejects():
    assert sanitize_filename('plan: final?.docx') == "plan- final-.docx"


PERSON = "Jane Doe 482913"


def test_a_person_folder_is_their_name_and_a_six_digit_number():
    assert numbered_person_folder("Jane", "Doe", 482913) == "Jane Doe 482913"
    assert numbered_person_folder("Jane", "Doe", 7) == "Jane Doe 000007"


def test_a_person_folder_cleans_the_name_like_any_other_folder():
    assert numbered_person_folder("Ana: Maria", "O/Brien", 100000) == "Ana- Maria O-Brien 100000"
    assert numbered_person_folder("", None, 123456) == "Faculty 123456"


def test_random_folder_numbers_are_always_six_digits():
    for _ in range(500):
        assert 100000 <= random_folder_number() <= 999999


def test_current_dossier_folder_has_no_year():
    assert dossiers_folder(PERSON) == "Jane Doe 482913/Dossiers"
    assert current_dossier_folder(PERSON) == "Jane Doe 482913/Dossiers"
    assert current_dossier_folder(PERSON, ["Fall 2024"]) == "Jane Doe 482913/Dossiers/Fall 2024"


def test_review_folder_names_include_the_review_year():
    started = date(2025, 9, 1)

    assert review_folder_name("annual", started) == "Annual 2025"
    assert review_folder_name("advancement", "2025-03-01") == "FET Advancement 2025"
    assert review_section_folder(
        PERSON,
        "advancement",
        started,
        "Course observations",
    ) == "Jane Doe 482913/Reviews/FET Advancement 2025/Course observations"


def test_review_root_folder_is_the_folder_the_president_opens():
    assert review_root_folder(PERSON, "tenure", "2026-09-01") == "Jane Doe 482913/Reviews/FET Tenure 2026"


def test_synopsis_lives_inside_the_shared_reviews_folder():
    folder = review_section_folder(PERSON, "tenure", "2026-09-01", SYNOPSIS)

    assert folder == "Jane Doe 482913/Reviews/FET Tenure 2026/Interview synopsis"
    assert folder.startswith(review_root_folder(PERSON, "tenure", "2026-09-01"))


def test_relocated_path_moves_the_current_dossier_under_its_review():
    stamped = "Jane Doe/Dossiers/Annual 2024"

    assert relocated_dossier_path(
        "Jane Doe/Dossiers/syllabus.pdf",
        "Jane Doe",
        stamped,
    ) == "Jane Doe/Dossiers/Annual 2024/syllabus.pdf"
    assert relocated_dossier_path(
        "Jane Doe/Dossiers/Fall/syllabus.pdf",
        "Jane Doe",
        stamped,
    ) == "Jane Doe/Dossiers/Annual 2024/Fall/syllabus.pdf"
    assert relocated_dossier_path(
        "old-uuid.pdf",
        "Jane Doe",
        stamped,
    ) == "Jane Doe/Dossiers/Annual 2024/old-uuid.pdf"
    assert relocated_dossier_path(
        "Jane Doe/Dossiers/Annual 2024/syllabus.pdf",
        "Jane Doe",
        stamped,
    ) == "Jane Doe/Dossiers/Annual 2024/syllabus.pdf"
