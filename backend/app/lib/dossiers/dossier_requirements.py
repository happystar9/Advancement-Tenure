"""Which dossier categories are required to submit and which are encouraged, and how far along a
dossier is. Submitting checks the same required list (app.lib.dossiers.dossier_submit).
"""

from app.lib.dossiers.dossier_submit import REQUIRED_DOSSIER_LABELS

ENCOURAGED_DOSSIER_LABELS = (
    "Division + department materials",
    "Service to Snow",
    "Service to the community",
    "Letter of support from other faculty",
    "Other",
)
REQUIRED = "required"
ENCOURAGED = "encouraged"


def category_requirement(label):
    if label in REQUIRED_DOSSIER_LABELS:
        return REQUIRED

    if label in ENCOURAGED_DOSSIER_LABELS:
        return ENCOURAGED

    return None


def file_count(node):
    return len(node.get("items") or []) + sum(file_count(folder) for folder in node.get("folders") or [])


def _progress(categories, labels):
    filled = {category.get("name") for category in categories or [] if file_count(category) > 0}

    return {"started": sum(1 for label in labels if label in filled), "total": len(labels)}


def dossier_progress(categories):
    required = _progress(categories, REQUIRED_DOSSIER_LABELS)

    return {
        "required": required,
        "encouraged": _progress(categories, ENCOURAGED_DOSSIER_LABELS),
        "hasRequiredFiles": required["started"] == required["total"],
    }
