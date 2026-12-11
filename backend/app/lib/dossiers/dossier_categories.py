from app.lib.docs.file_store import can_preview_doc
from app.lib.dossiers.dossier_requirements import category_requirement
from app.lib.js_values import parse_js_date
from app.lib.samples.shared_samples import dossier_samples_for_category


def _created_at_key(doc):
    parsed = parse_js_date(doc.get("createdAt"))

    return parsed.timestamp() if parsed is not None else float("-inf")


def to_doc_item(doc):
    item = {
        "id": doc.get("id"),
        "source": "doc",
        "name": doc.get("name"),
        "docType": doc.get("docType"),
        "canPreview": can_preview_doc(doc.get("docType")),
        "createdAt": doc.get("createdAt"),
        "fileModifiedAt": doc.get("fileModifiedAt"),
        "isSubmitted": doc.get("isSubmitted"),
        "isLocked": bool(doc.get("isLocked")),
        "uploadedBy": doc.get("uploadedBy"),
        "isFromAcademicAffairs": bool(doc.get("isFromAcademicAffairs")),
    }

    if doc.get("reviewType"):
        item["reviewType"] = doc.get("reviewType")

    if doc.get("reviewStarted"):
        item["reviewStarted"] = doc.get("reviewStarted")

    return item


def is_sample_doc(doc):
    return bool(doc.get("isSample")) or str(doc.get("name") or "").startswith("Sample ")


def is_root_doc(doc):
    return doc.get("folderId") is None


def child_folders_of(folders, parent_id):
    return sorted(
        [folder for folder in folders if folder.get("parentId") == parent_id],
        key=lambda folder: folder.get("name") or "",
    )


def to_folder_node(folder, all_docs, all_folders):
    items = sorted(
        [to_doc_item(doc) for doc in all_docs if doc.get("folderId") == folder.get("id")],
        key=_created_at_key,
        reverse=True,
    )
    nested = [
        to_folder_node(child, all_docs, all_folders)
        for child in child_folders_of(all_folders, folder.get("id"))
    ]

    return {
        "id": folder.get("id"),
        "name": folder.get("name"),
        "items": items,
        "folders": nested,
    }


def group_dossier_categories(categories, docs, folders):
    all_docs = docs if docs is not None else []
    all_folders = folders if folders is not None else []

    result = []

    for category in (categories if categories is not None else []):
        samples = dossier_samples_for_category(category.get("label"))
        items = sorted(
            [
                to_doc_item(doc)
                for doc in all_docs
                if doc.get("categoryId") == category.get("id")
                and is_root_doc(doc)
                and not is_sample_doc(doc)
            ],
            key=_created_at_key,
            reverse=True,
        )
        nested = [
            to_folder_node(folder, all_docs, all_folders)
            for folder in sorted(
                [
                    folder
                    for folder in all_folders
                    if folder.get("categoryId") == category.get("id")
                    and folder.get("parentId") is None
                ],
                key=lambda folder: folder.get("name") or "",
            )
        ]

        category_result = {
            "id": category.get("id"),
            "name": category.get("label"),
            "requirement": category_requirement(category.get("label")),
            "items": items,
            "folders": nested,
        }
        if samples:
            category_result["sample"] = samples[0]
            category_result["samples"] = samples

        result.append(category_result)

    return result


READONLY_LABELS = frozenset({
    "Action Plan for Faculty (Form E)",
    "Annual Evaluations",
    "Annual Reviews",
    "MOUs/LOAs",
})


def readonly_upload_error(label):
    if label in READONLY_LABELS:
        return f"{label} files cannot be uploaded"

    return ""


ACADEMIC_AFFAIRS_NAME = "Academic Affairs"

ACADEMIC_AFFAIRS_DELETE_ERROR = "Only Academic Affairs can remove a file it uploaded."

# Dossier sections Academic Affairs uploads into for a faculty member. The first
# label is the current one; later labels are older names still found in some databases.
ACADEMIC_AFFAIRS_SECTIONS = {
    "mou": {"labels": ("MOUs/LOAs", "MOU/LOA"), "noun": "MOUs/LOAs"},
    "annual-evaluations": {
        "labels": ("Annual Evaluations", "Annual Reviews", "Annual evaluations"),
        "noun": "annual evaluations",
    },
    "action-plan": {"labels": ("Action Plan for Faculty (Form E)",), "noun": "action plans"},
}
