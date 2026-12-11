from app.lib.dossiers.dossier_categories import group_dossier_categories

SAMPLE_CATEGORIES = [
    {"id": 1, "label": "Self evaluations"},
    {"id": 2, "label": "Student evaluations"},
    {"id": 3, "label": "MOU"},
]


def sample_doc(overrides=None):
    doc = {
        "id": 10,
        "categoryId": 1,
        "folderId": None,
        "name": "A1",
        "docType": "self_evaluation_a1",
        "createdAt": "2026-01-02T00:00:00Z",
        "isSubmitted": True,
        "uploadedBy": 42,
    }

    if overrides:
        doc.update(overrides)

    return doc


def test_returns_every_category_even_when_there_are_no_files():
    grouped = group_dossier_categories(SAMPLE_CATEGORIES, [], [])

    assert len(grouped) == len(SAMPLE_CATEGORIES)
    assert all(len(category["items"]) == 0 for category in grouped)
    assert all(len(category["folders"]) == 0 for category in grouped)

    student_evals = next(category for category in grouped if category["id"] == 2)
    assert student_evals is not None
    assert student_evals["name"] == "Student evaluations"


def test_lists_shared_samples_without_counting_legacy_sample_rows_as_dossier_files():
    categories = [{"id": 1, "label": "Self-evaluations (Forms A1 and A2)"}]
    grouped = group_dossier_categories(
        categories,
        [
            sample_doc({"id": 10, "name": "Real syllabus", "isSample": False}),
            sample_doc(
                {
                    "id": 11,
                    "name": "Sample - Self-evaluation",
                    "isSample": True,
                    "docType": "pdf",
                }
            ),
        ],
        [],
    )

    self_evals = grouped[0]
    assert [item["name"] for item in self_evals["items"]] == ["Real syllabus"]
    assert [item["id"] for item in self_evals["samples"]] == [
        "dossier-self-evaluation",
        "dossier-self-evaluation-2",
        "dossier-self-evaluation-3",
        "dossier-self-evaluation-form-a1",
        "dossier-self-evaluation-form-a2",
    ]
    assert self_evals["sample"]["id"] == "dossier-self-evaluation"


def test_treats_missing_categories_and_docs_as_empty_lists():
    assert group_dossier_categories(None, None, None) == []
    assert group_dossier_categories(None, None, None) == []
    assert group_dossier_categories(SAMPLE_CATEGORIES, None, None) == [
        {"id": 1, "name": "Self evaluations", "requirement": None, "items": [], "folders": []},
        {"id": 2, "name": "Student evaluations", "requirement": "required", "items": [], "folders": []},
        {"id": 3, "name": "MOU", "requirement": None, "items": [], "folders": []},
    ]
