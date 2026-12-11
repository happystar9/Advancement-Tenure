from datetime import datetime, timezone
from typing import Any

from app.errors import ValidationError
from app.lib.audit.audit_summary import action_summary, owned_phrase, same_faculty
from app.lib.docs.file_store import delete_file, save_file
from app.lib.docs.upload_files import file_name_from_upload, normalize_doc_type
from app.lib.request_ids import parse_positive_int
from app.lib.js_values import parse_js_date
from app.repositories.dossiers.dossier_insert import insert_dossier_doc
from app.repositories.dossiers.dossier_lookup import find_doc_type_id


def parse_optional_positive_int(value, error_message):
    if value is None or value == "":
        return None

    parsed = parse_positive_int(value)

    if not parsed:
        raise ValidationError(error_message)

    return parsed


def doc_type_from_file_name(file_name):
    dot_index = str(file_name or "").rfind(".")

    if dot_index < 0:
        return ""

    return normalize_doc_type(file_name[dot_index + 1 :])


def _original_name(file):
    name = getattr(file, "originalname", None) if file is not None else None

    return name if isinstance(name, str) else ""


def doc_type_from_upload(file):
    return doc_type_from_file_name(_original_name(file))


def dossier_upload_summary(actor, names, owner_faculty_id, owner_name):
    listed = ", ".join(names)

    if len(names) == 1:
        return action_summary(
            actor,
            f"added {listed} to",
            owned_phrase(actor, owner_faculty_id, owner_name, "dossier"),
        )

    folder_place = (
        "a dossier folder"
        if same_faculty(actor, owner_faculty_id)
        else owned_phrase(actor, owner_faculty_id, owner_name, "dossier folder")
    )

    return action_summary(
        actor,
        f"uploaded {len(names)} files to",
        f"{folder_place}: {listed}",
    )


def added_summary(actor, names, owner_faculty_id, owner_name):
    target = owned_phrase(actor, owner_faculty_id, owner_name, "dossier")

    if len(names) == 1:
        return action_summary(actor, f"added {names[0]} to", target)

    return action_summary(actor, f"added {len(names)} files to", target)


MAX_DOSSIER_UPLOAD_FILES = 50


def upload_files(req):
    files = req.files if isinstance(req.files, list) else []

    if files:
        return files

    if req.file:
        return [req.file]

    return []


def upload_name_error(file):
    if not file or not getattr(file, "buffer", None):
        return "File is required"

    if not file_name_from_upload(file):
        return "Name is required and must be 64 characters or fewer"

    return ""


async def store_dossier_docs(
    faculty_id,
    category_id,
    folder_id,
    files,
    modified_times=None,
    storage_folder=None,
    is_from_academic_affairs=False,
) -> dict[str, Any]:
    if len(files) > MAX_DOSSIER_UPLOAD_FILES:
        raise ValidationError("Too many files")

    ready = []

    for file in files:
        problem = upload_name_error(file)

        if problem:
            raise ValidationError(problem)

        name = file_name_from_upload(file)
        doc_type = doc_type_from_upload(file)
        doc_type_id = await find_doc_type_id(doc_type)

        if not doc_type_id:
            raise ValidationError(f"{name} is not an allowed file type")

        ready.append(
            {
                "file": file,
                "name": name,
                "docType": doc_type,
                "docTypeId": doc_type_id,
            }
        )

    docs = []
    dossier_id = None
    times = modified_times or []

    for index, item in enumerate(ready):
        file_path = await save_file(
            item["file"].buffer,
            item["file"].originalname,
            storage_folder,
        )
        inserted = await insert_dossier_doc(
            faculty_id=faculty_id,
            category_id=category_id,
            folder_id=folder_id,
            name=item["name"],
            doc_type_id=item["docTypeId"],
            file_path=file_path,
            file_modified_at=times[index] if index < len(times) else None,
            is_from_academic_affairs=is_from_academic_affairs,
        )
        dossier_id = inserted["dossierId"]
        docs.append(
            {
                "id": inserted["doc"]["id"],
                "name": inserted["doc"]["name"],
                "docType": item["docType"],
                "createdAt": inserted["doc"]["created_at"],
                "isSubmitted": inserted["doc"]["is_submitted"],
            }
        )

    return {"dossierId": dossier_id, "docs": docs}


def parse_file_modified_at(value):
    if value is None or value is False or value == "":
        return None

    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        return _from_epoch_ms(value)

    text = str(value).strip()

    if text.isdigit():
        return _from_epoch_ms(int(text))

    return parse_js_date(text)


def file_modified_values(raw, count):
    if isinstance(raw, list):
        values = raw
    elif raw is None or raw == "":
        values = []
    else:
        values = [raw]

    times = []

    for index in range(count):
        item = values[index] if index < len(values) else None
        times.append(parse_file_modified_at(item))

    return times


def _from_epoch_ms(value):
    number = float(value)

    if number <= 0:
        return None

    return datetime.fromtimestamp(number / 1000, tz=timezone.utc)


# Files that are already gone are skipped, so a partial cleanup can be retried.
async def remove_stored_files(file_paths):
    for file_path in file_paths:
        if not file_path:
            continue

        try:
            await delete_file(file_path)
        except OSError:
            continue
