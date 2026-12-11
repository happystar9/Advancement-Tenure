from typing import Any

from pydantic import BaseModel

from app.lib.dossiers.dossier_categories import ACADEMIC_AFFAIRS_NAME


class FacultyName(BaseModel):
    id: Any
    firstName: Any
    lastName: Any


class DossierDoc(BaseModel):
    id: Any
    name: Any
    docType: Any
    categoryId: Any
    folderId: Any
    createdAt: Any
    fileModifiedAt: Any = None
    isSubmitted: Any
    isLocked: Any
    uploadedBy: Any
    isSample: Any = False
    reviewType: Any = None
    reviewStarted: Any = None
    isFromAcademicAffairs: bool = False


class DossierCategory(BaseModel):
    id: Any
    label: Any


class DossierFolder(BaseModel):
    id: Any
    categoryId: Any
    parentId: Any
    name: Any


class FilePath(BaseModel):
    docId: Any
    filePath: Any


def faculty_name(row):
    if not row.get("first_name") or not row.get("last_name"):
        return None

    return f"{row['first_name']} {row['last_name']}"


def as_json_time(value):
    if value is None:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return value


def uploader_name(row, is_from_academic_affairs):
    if is_from_academic_affairs:
        return ACADEMIC_AFFAIRS_NAME

    return faculty_name(row)


def to_doc(row):
    is_from_academic_affairs = bool(row.get("is_from_academic_affairs"))

    return DossierDoc(
        id=row["id"],
        name=row["name"],
        docType=row["doc_type"],
        categoryId=row["category_id"],
        folderId=row.get("folder_id"),
        createdAt=row["created_at"],
        fileModifiedAt=as_json_time(row.get("file_modified_at")),
        isSubmitted=row["is_submitted"],
        isLocked=bool(row["is_locked"]),
        isSample=bool(row.get("is_sample", False)),
        uploadedBy=uploader_name(row, is_from_academic_affairs),
        reviewType=row.get("review_type"),
        reviewStarted=as_json_time(row.get("review_started")),
        isFromAcademicAffairs=is_from_academic_affairs,
    ).model_dump()
