import re
import secrets

from app.db import query
from app.repositories.people.storage_folder_repository import (
    claim_storage_folder,
    find_storage_folder_row,
)

OBSERVATIONS = "Course observations"
LETTERS = "Letters"
COMPREHENSIVE = "Comprehensive review"
SYNOPSIS = "Interview synopsis"
DOSSIER = "Dossier"
# The President is shared the Reviews folder.
REVIEWS_ROOT = "Reviews"

_ILLEGAL = re.compile(r'["*:<>?\\|/]+')
_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}
_REVIEW_TITLES = {
    "annual": "Annual",
    "advancement": "FET Advancement",
    "tenure": "FET Tenure",
    "advancement_+_tenure": "FET Advancement and Tenure",
    "interim": "FET Interim",
    "advancement_+_interim": "FET Advancement and Interim",
}


def sanitize_segment(value, fallback):
    text = _ILLEGAL.sub("-", str(value or ""))
    text = re.sub(r"\s+", " ", text).strip(" .")[:120].strip(" .")

    if not text or text.upper() in _RESERVED:
        return fallback

    return text


def sanitize_filename(original_name):
    base = str(original_name or "").replace("\\", "/").rsplit("/", 1)[-1].strip()
    stem, extension = _split_extension(base)

    return f"{sanitize_segment(stem, 'file')}{extension}"


def suffixed_filename(filename, number):
    stem, extension = _split_extension(filename)

    return f"{stem} ({number}){extension}"


def numbered_person_folder(first_name, last_name, number):
    name = sanitize_segment(f"{first_name or ''} {last_name or ''}".strip(), "Faculty")

    return f"{name} {int(number):06d}"


def random_folder_number():
    return 100000 + secrets.randbelow(900000)


def review_folder_name(review_type, started_on):
    title = _REVIEW_TITLES.get(str(review_type or ""), "Review")
    year = _review_year(started_on)
    label = f"{title} {year}" if year else title

    return sanitize_segment(label, "Review")


def dossiers_folder(person):
    return f"{person}/Dossiers"


def current_dossier_folder(person, extra_names=None):
    parts = [person, "Dossiers"]

    for name in extra_names or []:
        parts.append(sanitize_segment(name, "Folder"))

    return "/".join(parts)


def stamped_dossier_folder(person, review_type, started_on):
    return "/".join([
        person,
        "Dossiers",
        review_folder_name(review_type, started_on),
    ])


def review_root_folder(person, review_type, started_on, root=REVIEWS_ROOT):
    return "/".join([
        person,
        root,
        review_folder_name(review_type, started_on),
    ])


def review_section_folder(person, review_type, started_on, section, root=REVIEWS_ROOT):
    return "/".join([
        review_root_folder(person, review_type, started_on, root),
        sanitize_segment(section, "Files"),
    ])


def relocated_dossier_path(file_path, person, stamped_folder):
    path = str(file_path or "").replace("\\", "/").strip("/")
    prefix = f"{person}/Dossiers/"
    stamped_prefix = f"{stamped_folder}/"

    if path.startswith(stamped_prefix):
        return path

    if path.startswith(prefix):
        return f"{stamped_folder}/{path[len(prefix):]}"

    name = path.rsplit("/", 1)[-1] or "file"

    return f"{stamped_folder}/{name}"


def _split_extension(base):
    dot = base.rfind(".")

    if dot <= 0:
        return base, ""

    extension = base[dot:]

    if not re.fullmatch(r"\.[A-Za-z0-9]{1,16}", extension):
        return base, ""

    return base[:dot], extension.lower()


def _review_year(value):
    if hasattr(value, "year"):
        return value.year

    text = str(value or "")

    if len(text) >= 4 and text[:4].isdigit():
        return int(text[:4])

    return None


_MAX_FOLDER_CLAIMS = 20


async def faculty_storage_folder(faculty_id):
    """The person's own top folder, given a new name and number the first time it is needed."""
    row = await find_storage_folder_row(faculty_id)

    if not row:
        raise OSError("Could not save file")

    if row["storage_folder"]:
        return row["storage_folder"]

    for _ in range(_MAX_FOLDER_CLAIMS):
        candidate = numbered_person_folder(row["first_name"], row["last_name"], random_folder_number())
        stored = await claim_storage_folder(faculty_id, candidate)

        if stored:
            return stored

    raise OSError("Could not save file")


async def folder_for_dossier(faculty, folder_id=None, extra_names=None):
    names = await folder_name_chain(folder_id)
    names.extend(extra_names or [])

    return current_dossier_folder(await faculty_storage_folder(faculty.get("id")), names)


async def _review_names(review_id):
    result = await query(
        """SELECT
        review_type.type AS review_type,
        review.date_started,
        dossier.faculty_id
     FROM review
     JOIN review_type ON review_type.id = review.type_id
     JOIN dossier ON dossier.id = review.dossier_id
     WHERE review.id = $1""",
        [review_id],
    )

    return result.rows[0] if result.rows else None


async def folder_for_review(review_id, section, root=REVIEWS_ROOT):
    row = await _review_names(review_id)

    if not row:
        raise OSError("Could not save file")

    return review_section_folder(
        await faculty_storage_folder(row["faculty_id"]),
        row["review_type"],
        row["date_started"],
        section,
        root,
    )


async def review_files_folder(review_id):
    row = await _review_names(review_id)

    if not row:
        return None

    person = await faculty_storage_folder(row["faculty_id"])

    return review_root_folder(person, row["review_type"], row["date_started"])


async def folder_name_chain(folder_id):
    if not folder_id:
        return []

    result = await query(
        """WITH RECURSIVE chain AS (
        SELECT id, parent_id, name, 1 AS depth
        FROM dossier_folder
        WHERE id = $1
        UNION ALL
        SELECT folder.id, folder.parent_id, folder.name, chain.depth + 1
        FROM dossier_folder folder
        JOIN chain ON folder.id = chain.parent_id
     )
     SELECT name
     FROM chain
     ORDER BY depth DESC""",
        [folder_id],
    )

    return [row["name"] for row in result.rows]
