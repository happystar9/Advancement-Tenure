import logging
import re

from app.lib.docs.file_store import delete_file, list_folder, move_file, replace_file
from app.lib.docs.storage_location import LETTERS, folder_for_review, sanitize_filename
from app.lib.fet_forms.letter_response import (
    author_role_for_faculty,
    author_role_label,
    to_response_dto,
)
from app.repositories.fet_forms.form_doc_repository import move_doc_path

logger = logging.getLogger("app")

LOR_FOLDER = "Letter of Recommendation"
DISSENT_FOLDER = "Dissenting letter"
OTHER_RESPONSE_FOLDER = "Other responses"
LOR_FILE_NAME = "LoR.pdf"
RESPONSE_FILE_NAME = "response.txt"
RESPONSE_FOLDERS = {
    "candidate": "Candidate response",
    "chair": "Chair response",
    "dean": "Dean response",
}
_VERSIONED = re.compile(r"^v(\d+)-", re.IGNORECASE)


async def lor_folder(review_id):
    return f"{await folder_for_review(review_id, LETTERS)}/{LOR_FOLDER}"


async def dissent_folder(review_id):
    return f"{await folder_for_review(review_id, LETTERS)}/{DISSENT_FOLDER}"


async def response_folder(review_id, kind):
    return f"{await lor_folder(review_id)}/{response_folder_name(kind)}"


def response_folder_name(role):
    return RESPONSE_FOLDERS.get(role, OTHER_RESPONSE_FOLDER)


def response_role(faculty_id, review):
    return author_role_for_faculty(faculty_id, review)


def next_version(paths):
    numbers = [0]

    for path in paths:
        match = _VERSIONED.match(_base_name(path))

        if match:
            numbers.append(int(match.group(1)))

    return max(numbers) + 1


def archived_lor_name(file_path, version):
    name = _base_name(file_path)
    extension = name[name.rfind("."):].lower() if "." in name else ".pdf"

    return f"v{version}-LoR{extension}"


def response_archive_moves(paths, version):
    return [
        (path, f"{folder}/v{version}-{name}")
        for path, folder, name in _current_response_files(paths)
        if name != RESPONSE_FILE_NAME
    ]


def stale_response_texts(paths):
    return [
        path
        for path, _folder, name in _current_response_files(paths)
        if name == RESPONSE_FILE_NAME
    ]


def archived_response_texts(responses, version):
    texts = []

    for response in responses:
        if not response.get("isSubmitted"):
            continue

        folder = response_folder_name(response.get("authorRole"))
        texts.append((f"{folder}/v{version}-{RESPONSE_FILE_NAME}", response_file_text(response)))

    return texts


def attachment_file_name(original_name):
    name = sanitize_filename(original_name)

    if name.lower() == RESPONSE_FILE_NAME or _VERSIONED.match(name):
        return f"file-{name}"

    return name


def response_file_text(response):
    return response_text(
        response.get("authorName"),
        response.get("authorRole"),
        response.get("updatedAt"),
        response.get("content"),
    )


def response_text(author_name, role, submitted_at, content):
    body = str(content or "").strip() or "(No written response. See the attached files.)"
    lines = [
        "Response to the Letter of Recommendation",
        f"From: {author_name or 'Unknown'} ({author_role_label(role)})",
        f"Submitted: {submitted_at or 'Unknown'}",
        "",
        body,
        "",
    ]

    return "\n".join(lines)


async def archive_current_letter(folder, current_path):
    paths = await list_folder(folder)
    version = next_version(paths)
    archived_path = f"{folder}/{archived_lor_name(current_path, version)}"

    await move_file(current_path, archived_path)

    return {"version": version, "archived_path": archived_path, "paths": paths}


async def restore_archived_letter(archive, current_path):
    try:
        await move_file(archive["archived_path"], current_path)
    except OSError:
        logger.exception("Could not restore the previous letter of recommendation")


def superseded_responses(rows, review):
    return [to_response_dto(row, review) for row in rows]


async def archive_responses_quietly(folder, responses, version=None):
    try:
        paths = await list_folder(folder)
        await _archive_responses(folder, paths, responses, version or next_version(paths))
    except Exception:
        logger.exception("Could not version the letter responses in SharePoint")


async def save_response_text_quietly(review_id, mine):
    if not mine or not mine.get("isSubmitted"):
        return

    try:
        folder = await response_folder(review_id, mine.get("authorRole"))
        text = response_file_text(mine)
        await replace_file(f"{folder}/{RESPONSE_FILE_NAME}", text.encode("utf-8"))
    except Exception:
        logger.exception("Could not save the letter response text to SharePoint")


async def _archive_responses(folder, paths, responses, version):
    for path, text in archived_response_texts(responses, version):
        await replace_file(f"{folder}/{path}", text.encode("utf-8"))

    for path in stale_response_texts(paths):
        await delete_file(f"{folder}/{path}")

    for source, dest in response_archive_moves(paths, version):
        await move_file(f"{folder}/{source}", f"{folder}/{dest}")
        await move_doc_path(f"{folder}/{source}", f"{folder}/{dest}")


def _current_response_files(paths):
    folders = {*RESPONSE_FOLDERS.values(), OTHER_RESPONSE_FOLDER}
    files = []

    for path in paths:
        parts = path.split("/")

        if len(parts) == 2 and parts[0] in folders and not _VERSIONED.match(parts[1]):
            files.append((path, parts[0], parts[1]))

    return files


def _base_name(path):
    return str(path or "").replace("\\", "/").rsplit("/", 1)[-1]
