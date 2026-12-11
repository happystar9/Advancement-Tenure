from collections.abc import Collection

from app.errors import HttpError

MAX_NAME_LENGTH = 64
FORM_UPLOAD_TYPES = frozenset({"pdf", "docx"})
TYPE_NOT_ALLOWED = "File type is not allowed"


def normalize_doc_type(value):
    if not isinstance(value, str):
        return ""

    return value.strip().removeprefix(".").lower()


def upload_type_from_name(original_name):
    if not isinstance(original_name, str):
        return ""

    dot_index = original_name.rfind(".")

    if dot_index < 0:
        return ""

    return normalize_doc_type(original_name[dot_index + 1:])


def upload_name_from_file_name(file_name):
    name = str(file_name or "").strip()

    if not name:
        return ""

    return name[:MAX_NAME_LENGTH]


def file_name_from_upload(file):
    original_name = getattr(file, "originalname", None) if file is not None else None

    if not isinstance(original_name, str):
        return ""

    return upload_name_from_file_name(original_name)


def is_allowed_form_upload_type(doc_type):
    return doc_type in FORM_UPLOAD_TYPES


def _is_allowed_type(doc_type, allowed):
    if allowed is None:
        return bool(doc_type)

    return doc_type in allowed


def read_form_upload(file, allowed: Collection[str] | None = FORM_UPLOAD_TYPES, type_error=TYPE_NOT_ALLOWED):
    """Validates an uploaded file; allowed=None accepts any file that has an extension."""
    if file is None or not getattr(file, "buffer", None):
        raise HttpError(400, "File is required")

    name = file_name_from_upload(file)
    doc_type = upload_type_from_name(file.originalname)

    if not name:
        raise HttpError(400, "Name is required and must be 64 characters or fewer")

    if not _is_allowed_type(doc_type, allowed):
        raise HttpError(400, type_error)

    return {"name": name, "docType": doc_type, "file": file}
