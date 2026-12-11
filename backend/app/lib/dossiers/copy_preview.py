from app.lib.dossiers.copy_rules import COPYABLE_LABELS, COVER_LETTER_LABEL

# The order the copy wizard lists copyable categories in.
COPY_CATEGORY_ORDER = (
    COVER_LETTER_LABEL,
    "Current curriculum vitae",
    "Syllabi — at least the last 3 years",
    "Sample assignments and assessments",
    "Faculty Development Plan (From the last 3 years)",
    "Self-evaluations (Forms A1 and A2)",
    "Division + department materials",
    "Service to Snow",
    "Service to the community",
    "Other",
)

# Copy names that differ from the stored category label.
COPY_DISPLAY_NAMES = {
    COVER_LETTER_LABEL: "Letter of Application",
    "Self-evaluations (Forms A1 and A2)": "Self-evaluations (In Person/IVC (Form A1) or Online (Form A2))",
    "Other": "Additional Materials",
}


def display_name_for_label(label):
    return COPY_DISPLAY_NAMES.get(label) or label


def copy_categories():
    """The categories a past dossier can copy from, with the names and limits the wizard shows."""
    return [
        {
            "label": label,
            "displayName": display_name_for_label(label),
            "isSingleFile": label == COVER_LETTER_LABEL,
        }
        for label in COPY_CATEGORY_ORDER
        if label in COPYABLE_LABELS
    ]


def _item_path(item, folders_by_source, category_labels):
    names = []
    parent_id = item.get("parentSourceId")
    seen = set()

    while parent_id and parent_id not in seen:
        seen.add(parent_id)
        parent = folders_by_source.get(parent_id)

        if not parent:
            break

        names.append(parent["name"])
        parent_id = parent.get("parentSourceId")

    names.reverse()
    category = display_name_for_label(category_labels.get(item.get("categoryId")) or "")

    return " / ".join([category, *names, item["name"]])


def _preview_line(item, folders_by_source, category_labels, line_id):
    return {
        "id": line_id,
        "path": _item_path(item, folders_by_source, category_labels),
        "name": item["name"],
        "renamedFrom": item.get("renamedFrom"),
    }


def copy_preview(plan, category_labels):
    """What a copy plan will create, one line per folder and file, for the confirm step."""
    folders_by_source = {folder["sourceId"]: folder for folder in plan["folders"]}
    lines = [
        _preview_line(folder, folders_by_source, category_labels, f"folder-{folder['sourceId']}")
        for folder in plan["folders"]
    ]
    lines += [
        _preview_line(doc, folders_by_source, category_labels, f"doc-{doc['sourceId']}")
        for doc in plan["docs"]
    ]

    return {"lines": lines, "replacesLetter": len(plan["replaceDocIds"]) > 0}
