import pytest

from app.errors import ValidationError
from app.lib.dossiers.dossier_folder_name import (
    is_valid_folder_name,
    normalize_folder_name,
    parse_folder_upload_list,
    parse_relative_path,
)


def test_normalize_folder_name_trims_strings_and_treats_non_strings_as_empty():
    assert normalize_folder_name("  Fall 2025  ") == "Fall 2025"
    assert normalize_folder_name(None) == ""


def test_is_valid_folder_name_accepts_a_normal_folder_name():
    assert is_valid_folder_name("Fall 2025") is True


def test_is_valid_folder_name_rejects_empty_dot_traversal_slash_and_overlong_names():
    assert is_valid_folder_name("") is False
    assert is_valid_folder_name(".") is False
    assert is_valid_folder_name("..") is False
    assert is_valid_folder_name("Fall/2025") is False
    assert is_valid_folder_name("Fall\\2025") is False
    assert is_valid_folder_name("a" * 65) is False


def test_parse_relative_path_splits_nested_folders_and_the_file_name():
    assert parse_relative_path("Fall 2025/ENGL 1010/syllabus.pdf") == {
        "folderNames": ["Fall 2025", "ENGL 1010"],
        "fileName": "syllabus.pdf",
    }


def test_parse_relative_path_allows_a_file_at_the_destination_with_no_extra_folders():
    assert parse_relative_path("syllabus.pdf") == {
        "folderNames": [],
        "fileName": "syllabus.pdf",
    }


def test_parse_relative_path_accepts_backslash_separators():
    assert parse_relative_path("Fall 2025\\syllabus.pdf") == {
        "folderNames": ["Fall 2025"],
        "fileName": "syllabus.pdf",
    }


DEEP_PATH = "/".join([f"d{index}" for index in range(20)] + ["a.pdf"])


@pytest.mark.parametrize(
    ("relative_path", "message"),
    [
        ("", "Relative path is required"),
        ("/abs/a.pdf", "Invalid relative path"),
        ("Fall//a.pdf", "Invalid relative path"),
        ("../secret/a.pdf", "Invalid folder name in path"),
        ("Fall/./a.pdf", "Invalid folder name in path"),
        (DEEP_PATH, "Folder path is too deep"),
    ],
)
def test_parse_relative_path_rejects_missing_absolute_empty_traversal_and_over_deep_paths(
    relative_path, message
):
    with pytest.raises(ValidationError, match=f"^{message}$"):
        parse_relative_path(relative_path)


def test_parse_folder_upload_list_pairs_files_with_nested_relative_paths():
    parsed = parse_folder_upload_list(
        [{"originalname": "a.pdf"}],
        ["Fall 2025/ENGL 1010/a.pdf"],
    )

    assert len(parsed) == 1
    assert parsed[0]["folderNames"] == ["Fall 2025", "ENGL 1010"]
    assert parsed[0]["fileName"] == "a.pdf"


@pytest.mark.parametrize(
    ("files", "relative_paths", "message"),
    [
        ([], [], "Files are required"),
        ([{"originalname": "a.pdf"}], [], "Each file needs a relative path"),
        ([{"originalname": "a.pdf"}], ["../secret/a.pdf"], "Invalid folder name in path"),
    ],
)
def test_parse_folder_upload_list_rejects_missing_files_mismatched_paths_and_traversal(
    files, relative_paths, message
):
    with pytest.raises(ValidationError, match=f"^{message}$"):
        parse_folder_upload_list(files, relative_paths)


def test_parse_folder_upload_list_keeps_disallowed_types_in_the_parsed_list():
    parsed = parse_folder_upload_list(
        [{"originalname": "notes.exe"}, {"originalname": "syllabus.pdf"}],
        ["Course/notes.exe", "Course/syllabus.pdf"],
    )

    assert len(parsed) == 2
    assert parsed[0]["fileName"] == "notes.exe"
    assert parsed[1]["fileName"] == "syllabus.pdf"
