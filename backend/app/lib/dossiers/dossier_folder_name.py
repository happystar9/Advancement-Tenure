import re
from typing import Any

from app.errors import ValidationError

MAX_FOLDER_NAME_LENGTH = 64
MAX_PATH_SEGMENTS = 20
MAX_FOLDER_UPLOAD_FILES = 50


def normalize_folder_name(value):
    if not isinstance(value, str):
        return ""

    return value.strip()


def is_valid_folder_name(name):
    if not name:
        return False

    if len(name) > MAX_FOLDER_NAME_LENGTH:
        return False

    if name == "." or name == "..":
        return False

    if "/" in name or "\\" in name:
        return False

    return True


def parse_relative_path(relative_path) -> dict[str, Any]:
    if not isinstance(relative_path, str):
        raise ValidationError("Relative path is required")

    trimmed = relative_path.strip()

    if not trimmed:
        raise ValidationError("Relative path is required")

    if trimmed.startswith("/") or trimmed.startswith("\\"):
        raise ValidationError("Invalid relative path")

    parts = re.split(r"[/\\]", trimmed)

    if any(part == "" for part in parts):
        raise ValidationError("Invalid relative path")

    if len(parts) > MAX_PATH_SEGMENTS:
        raise ValidationError("Folder path is too deep")

    file_name = parts[-1]
    folder_names = parts[:-1]

    if not file_name or file_name == "." or file_name == "..":
        raise ValidationError("Invalid relative path")

    for folder_name in folder_names:
        if not is_valid_folder_name(folder_name):
            raise ValidationError("Invalid folder name in path")

    return {"folderNames": folder_names, "fileName": file_name}


def to_string_list(value):
    if value is None:
        return []

    if isinstance(value, list):
        return [str(entry) for entry in value]

    return [str(value)]


def parse_folder_upload_list(files, relative_paths) -> list[dict[str, Any]]:
    uploads = files if isinstance(files, list) else []
    paths = to_string_list(relative_paths)

    if len(uploads) == 0:
        raise ValidationError("Files are required")

    if len(uploads) > MAX_FOLDER_UPLOAD_FILES:
        raise ValidationError("Too many files")

    if len(uploads) != len(paths):
        raise ValidationError("Each file needs a relative path")

    items = []

    for index in range(len(uploads)):
        parsed = parse_relative_path(paths[index])
        items.append({
            "file": uploads[index],
            "folderNames": parsed["folderNames"],
            "fileName": parsed["fileName"],
        })

    return items
