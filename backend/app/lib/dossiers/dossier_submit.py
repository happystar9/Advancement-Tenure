REQUIRED_DOSSIER_LABELS = (
    "Cover letter",
    "Current curriculum vitae",
    "Syllabi — at least the last 3 years",
    "Sample assignments and assessments",
    "Faculty Development Plan (From the last 3 years)",
    "Self-evaluations (Forms A1 and A2)",
    "Student evaluations",
)


def required_dossier_percent(filled_labels):
    filled = set(filled_labels or [])
    count = sum(1 for label in REQUIRED_DOSSIER_LABELS if label in filled)

    return int(count * 100 / len(REQUIRED_DOSSIER_LABELS) + 0.5)


NOT_DUE_ERROR = "Cannot submit dossier. You are not due for a FET review."


def dossier_submit_error(is_submitted, has_fet_review, filled_labels):
    if is_submitted:
        return "This dossier has already been submitted"

    if not has_fet_review:
        return NOT_DUE_ERROR

    filled = set(filled_labels or [])
    missing = [label for label in REQUIRED_DOSSIER_LABELS if label not in filled]

    if missing:
        return "Cannot submit dossier. Not all required fields have files in them."

    return None
