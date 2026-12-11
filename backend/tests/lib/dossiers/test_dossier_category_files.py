from app.lib.dossiers.dossier_categories import group_dossier_categories
from tests.lib.dossiers.test_dossier_categories import SAMPLE_CATEGORIES, sample_doc


def test_groups_docs_by_category_id_and_maps_label_and_doc_fields():
    grouped = group_dossier_categories(
        SAMPLE_CATEGORIES,
        [
            sample_doc(),
            sample_doc(
                {
                    "id": 11,
                    "name": "A2",
                    "docType": "self_evaluation_a2",
                    "createdAt": "2026-01-03T00:00:00Z",
                    "isSubmitted": False,
                    "uploadedBy": None,
                }
            ),
            sample_doc(
                {
                    "id": 12,
                    "categoryId": 3,
                    "name": "MOU",
                    "docType": "mou",
                    "createdAt": "2025-08-15T00:00:00Z",
                    "uploadedBy": None,
                }
            ),
            sample_doc(
                {
                    "id": 99,
                    "categoryId": 99,
                    "name": "Uncategorized",
                    "docType": "other",
                    "createdAt": "2026-01-01T00:00:00Z",
                }
            ),
        ],
        [],
    )

    self_evals = next(category for category in grouped if category["id"] == 1)
    assert len(self_evals["items"]) == 2
    assert self_evals["items"][0] == {
        "id": 11,
        "source": "doc",
        "name": "A2",
        "docType": "self_evaluation_a2",
        "canPreview": False,
        "createdAt": "2026-01-03T00:00:00Z",
        "fileModifiedAt": None,
        "isSubmitted": False,
        "isLocked": False,
        "uploadedBy": None,
        "isFromAcademicAffairs": False,
    }
    assert self_evals["items"][1]["name"] == "A1"
    assert self_evals["items"][1]["uploadedBy"] == 42

    mou = next(category for category in grouped if category["id"] == 3)
    assert len(mou["items"]) == 1
    assert mou["items"][0]["name"] == "MOU"

    student_evals = next(category for category in grouped if category["id"] == 2)
    assert len(student_evals["items"]) == 0
    assert self_evals["items"][1]["canPreview"] is False


def test_marks_previewable_file_types_from_the_backend_list():
    grouped = group_dossier_categories(
        SAMPLE_CATEGORIES,
        [sample_doc({"id": 20, "name": "CV", "docType": "pdf"})],
        [],
    )
    self_evals = next(category for category in grouped if category["id"] == 1)

    assert self_evals["items"][0]["canPreview"] is True


def test_nests_files_under_folders_and_keeps_root_files_on_the_category():
    grouped = group_dossier_categories(
        SAMPLE_CATEGORIES,
        [
            sample_doc({"id": 10, "name": "Root", "createdAt": "2026-01-02T00:00:00Z"}),
            sample_doc(
                {
                    "id": 11,
                    "folderId": 2,
                    "name": "Nested",
                    "createdAt": "2026-01-03T00:00:00Z",
                }
            ),
        ],
        [
            {"id": 1, "categoryId": 1, "parentId": None, "name": "Year 1"},
            {"id": 2, "categoryId": 1, "parentId": 1, "name": "Course"},
            {"id": 3, "categoryId": 1, "parentId": None, "name": "Empty"},
        ],
    )

    self_evals = next(category for category in grouped if category["id"] == 1)
    assert len(self_evals["items"]) == 1
    assert self_evals["items"][0]["name"] == "Root"
    assert len(self_evals["folders"]) == 2
    assert self_evals["folders"][0]["name"] == "Empty"
    assert len(self_evals["folders"][0]["items"]) == 0
    assert len(self_evals["folders"][0]["folders"]) == 0
    assert self_evals["folders"][1]["name"] == "Year 1"
    assert len(self_evals["folders"][1]["folders"]) == 1
    assert self_evals["folders"][1]["folders"][0]["name"] == "Course"
    assert len(self_evals["folders"][1]["folders"][0]["items"]) == 1
    assert self_evals["folders"][1]["folders"][0]["items"][0]["name"] == "Nested"
