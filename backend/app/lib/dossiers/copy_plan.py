from typing import Any

from app.errors import ValidationError
from app.lib.dossiers.copy_rules import (
    COVER_LETTER_LABEL,
    is_copyable_label,
    next_copy_name,
)

NOT_IN_DOSSIER = "Those items are not in the selected dossier"
CANNOT_COPY = "Those items cannot be copied"
NOTHING_SELECTED = "Select a file or folder to copy"
ONE_LETTER = "Letter of Application can only copy one file"
LETTER_LOCKED = "The current Letter of Application cannot be replaced."


class NothingToCopy(ValidationError):
    def __init__(self):
        super().__init__(NOTHING_SELECTED)


def build_copy_plan(
    source_folders,
    source_docs,
    dest_folders,
    dest_docs,
    category_ids,
    folder_ids,
    doc_ids,
    academic_year,
    category_labels,
) -> dict[str, Any]:
    folders_by_id = {folder["id"]: folder for folder in source_folders}
    docs_by_id = {doc["id"]: doc for doc in source_docs}
    require_copyable_selection(
        category_ids,
        folder_ids,
        doc_ids,
        folders_by_id,
        docs_by_id,
        category_labels,
    )

    if not category_ids and not folder_ids and not doc_ids:
        raise NothingToCopy()

    content_folder_ids = folders_for_content(source_folders, category_ids, folder_ids)
    cover_folder_ids = folders_for_content(
        cover_folders(source_folders),
        category_ids,
        folder_ids,
    )
    docs = docs_to_copy(
        source_docs,
        category_ids,
        doc_ids,
        content_folder_ids | cover_folder_ids,
    )
    docs = single_cover_letter(
        docs,
        source_folders,
        category_ids,
        folder_ids,
        doc_ids,
    )
    structure_ids = structure_folder_ids(content_folder_ids, docs, folders_by_id)
    structure = [
        folders_by_id[folder_id]
        for folder_id in structure_ids
        if folders_by_id[folder_id]["label"] != COVER_LETTER_LABEL
    ]

    if not docs and not structure:
        raise NothingToCopy()

    replace_ids = []

    if any(doc["label"] == COVER_LETTER_LABEL for doc in docs):
        replace_ids = cover_replacements(dest_docs)
        locked = [
            doc for doc in dest_docs
            if doc["id"] in replace_ids and doc.get("isLocked")
        ]

        if locked:
            raise ValidationError(LETTER_LOCKED)

    taken = root_names(dest_folders, dest_docs, replace_ids)
    planned_folders = assign_folders(structure, folders_by_id, taken, academic_year)
    planned_docs = assign_docs(docs, taken, academic_year)

    return {
        "folders": planned_folders,
        "docs": planned_docs,
        "replaceDocIds": replace_ids,
    }


def require_copyable_selection(
    category_ids,
    folder_ids,
    doc_ids,
    folders_by_id,
    docs_by_id,
    category_labels,
):
    for category_id in category_ids:
        label = category_labels.get(category_id)

        if label is None:
            raise ValidationError(NOT_IN_DOSSIER)

        if not is_copyable_label(label):
            raise ValidationError(CANNOT_COPY)

    for folder_id in folder_ids:
        folder = folders_by_id.get(folder_id)

        if not folder:
            raise ValidationError(NOT_IN_DOSSIER)

        if not is_copyable_label(folder["label"]):
            raise ValidationError(CANNOT_COPY)

    for doc_id in doc_ids:
        doc = docs_by_id.get(doc_id)

        if not doc:
            raise ValidationError(NOT_IN_DOSSIER)

        if doc.get("isSample") or not is_copyable_label(doc["label"]):
            raise ValidationError(CANNOT_COPY)


def cover_folders(source_folders):
    return [
        folder for folder in source_folders if folder["label"] == COVER_LETTER_LABEL
    ]


def folders_for_content(source_folders, category_ids, folder_ids):
    chosen = set()
    children = {}

    for folder in source_folders:
        children.setdefault(folder.get("parentId"), []).append(folder["id"])

        if folder["categoryId"] in category_ids or folder["id"] in folder_ids:
            chosen.add(folder["id"])

    pending = list(chosen)

    while pending:
        parent_id = pending.pop()

        for child_id in children.get(parent_id, []):
            if child_id in chosen:
                continue

            chosen.add(child_id)
            pending.append(child_id)

    return chosen


def docs_to_copy(source_docs, category_ids, doc_ids, content_folder_ids):
    chosen = []

    for doc in source_docs:
        if doc.get("isSample"):
            continue

        in_folder = doc.get("folderId") in content_folder_ids
        selected = (
            doc["id"] in doc_ids
            or doc["categoryId"] in category_ids
            or in_folder
        )

        if selected:
            chosen.append(doc)

    return chosen


def single_cover_letter(docs, source_folders, category_ids, folder_ids, doc_ids):
    cover = [doc for doc in docs if doc["label"] == COVER_LETTER_LABEL]
    others = [doc for doc in docs if doc["label"] != COVER_LETTER_LABEL]

    if len(cover) <= 1:
        return others + cover

    cover_folder_selected = any(
        folder["id"] in folder_ids and folder["label"] == COVER_LETTER_LABEL
        for folder in source_folders
    )
    cover_doc_selected = any(doc["id"] in doc_ids for doc in cover)

    if cover_folder_selected or cover_doc_selected:
        raise ValidationError(ONE_LETTER)

    newest = max(cover, key=lambda doc: (str(doc.get("createdAt") or ""), doc["id"]))

    return others + [newest]


def structure_folder_ids(content_folder_ids, docs, folders_by_id):
    chosen = set(content_folder_ids)

    for folder_id in list(content_folder_ids):
        chosen.update(ancestor_ids(folder_id, folders_by_id))

    for doc in docs:
        if doc["label"] == COVER_LETTER_LABEL or not doc.get("folderId"):
            continue

        chosen.add(doc["folderId"])
        chosen.update(ancestor_ids(doc["folderId"], folders_by_id))

    return chosen


def ancestor_ids(folder_id, folders_by_id):
    found = []
    parent = folders_by_id.get(folder_id, {}).get("parentId")
    seen = set()

    while parent and parent not in seen and parent in folders_by_id:
        seen.add(parent)
        found.append(parent)
        parent = folders_by_id[parent].get("parentId")

    return found


def cover_replacements(dest_docs):
    return [
        doc["id"]
        for doc in dest_docs
        if doc["label"] == COVER_LETTER_LABEL and not doc.get("isSample")
    ]


def root_names(dest_folders, dest_docs, replace_ids):
    taken = {}
    replaced = set(replace_ids)

    for folder in dest_folders:
        if folder.get("parentId"):
            continue

        claim_name(taken, ("root", folder["categoryId"]), folder["name"])

    for doc in dest_docs:
        if doc.get("isSample") or doc.get("folderId") or doc["id"] in replaced:
            continue

        claim_name(taken, ("root", doc["categoryId"]), doc["name"])

    return taken


def claim_name(taken, place, name):
    taken.setdefault(place, set()).add(name.lower())


def assign_folders(structure, folders_by_id, taken, academic_year):
    ordered = sorted(
        structure,
        key=lambda folder: (
            folder_depth(folder, folders_by_id),
            folder["name"].lower(),
            folder["id"],
        ),
    )
    planned = []

    for folder in ordered:
        place = folder_place(folder)
        name, renamed_from = next_copy_name(
            folder["name"],
            taken.get(place, set()),
            academic_year,
            False,
        )
        claim_name(taken, place, name)
        planned.append({
            "sourceId": folder["id"],
            "categoryId": folder["categoryId"],
            "parentSourceId": folder.get("parentId"),
            "name": name,
            "renamedFrom": renamed_from,
        })

    return planned


def assign_docs(docs, taken, academic_year):
    ordered = sorted(docs, key=lambda doc: (doc["name"].lower(), doc["id"]))
    planned = []

    for doc in ordered:
        parent_source_id = None if doc["label"] == COVER_LETTER_LABEL else doc.get("folderId")
        place = ("root", doc["categoryId"]) if parent_source_id is None else ("folder", parent_source_id)
        name, renamed_from = next_copy_name(
            doc["name"],
            taken.get(place, set()),
            academic_year,
            True,
        )
        claim_name(taken, place, name)
        planned.append({
            "sourceId": doc["id"],
            "categoryId": doc["categoryId"],
            "parentSourceId": parent_source_id,
            "name": name,
            "renamedFrom": renamed_from,
            "filePath": doc.get("filePath"),
            "docTypeId": doc.get("docTypeId"),
            "fileModifiedAt": doc.get("fileModifiedAt"),
            "createdAt": doc.get("createdAt"),
        })

    return planned


def folder_place(folder):
    if folder.get("parentId"):
        return ("folder", folder["parentId"])

    return ("root", folder["categoryId"])


def folder_depth(folder, folders_by_id):
    return len(ancestor_ids(folder["id"], folders_by_id))
