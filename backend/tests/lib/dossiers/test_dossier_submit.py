from app.lib.dossiers.dossier_submit import (
    NOT_DUE_ERROR,
    REQUIRED_DOSSIER_LABELS,
    dossier_submit_error,
    required_dossier_percent,
)


def test_rejects_submit_when_no_fet_review_is_due():
    error = dossier_submit_error(
        is_submitted=False,
        has_fet_review=False,
        filled_labels=REQUIRED_DOSSIER_LABELS,
    )

    assert error == NOT_DUE_ERROR


def test_rejects_submit_when_a_required_category_is_empty():
    filled = [
        label for label in REQUIRED_DOSSIER_LABELS if label != "Cover letter"
    ]
    error = dossier_submit_error(
        is_submitted=False,
        has_fet_review=True,
        filled_labels=filled,
    )

    assert error == "Cannot submit dossier. Not all required fields have files in them."


def test_rejects_a_second_submit():
    error = dossier_submit_error(
        is_submitted=True,
        has_fet_review=True,
        filled_labels=REQUIRED_DOSSIER_LABELS,
    )

    assert error == "This dossier has already been submitted"


def test_requires_sample_assignments():
    assert "Sample assignments and assessments" in REQUIRED_DOSSIER_LABELS


def test_requires_development_plan_and_self_evaluations():
    assert "Faculty Development Plan (From the last 3 years)" in REQUIRED_DOSSIER_LABELS
    assert "Self-evaluations (Forms A1 and A2)" in REQUIRED_DOSSIER_LABELS
    assert "Student evaluations" in REQUIRED_DOSSIER_LABELS


def test_allows_submit_before_a_fet_is_assigned():
    error = dossier_submit_error(
        is_submitted=False,
        has_fet_review=True,
        filled_labels=REQUIRED_DOSSIER_LABELS,
    )

    assert error is None


def test_mous_are_not_required_to_submit():
    assert "MOUs/LOAs" not in REQUIRED_DOSSIER_LABELS


def test_dossier_percent_counts_required_sections_only():
    assert required_dossier_percent([]) == 0
    assert required_dossier_percent(["Cover letter", "Service to Snow"]) == 14
    assert required_dossier_percent(REQUIRED_DOSSIER_LABELS) == 100
