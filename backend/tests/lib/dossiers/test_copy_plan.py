import pytest

from app.errors import ValidationError
from app.lib.dossiers.copy_plan import (
    CANNOT_COPY,
    LETTER_LOCKED,
    NOTHING_SELECTED,
    NothingToCopy,
    build_copy_plan,
)
from app.lib.dossiers.copy_rules import (
    COPYABLE_LABELS,
    is_copyable_label,
    next_copy_name,
)

SYLLABI = "Syllabi — at least the last 3 years"
SERVICE = "Service to Snow"
COVER = "Cover letter"
YEAR = "2024-25"


def folder(folder_id, category_id, name, label, parent_id=None):
    return {
        "id": folder_id,
        "categoryId": category_id,
        "parentId": parent_id,
        "name": name,
        "label": label,
    }


def doc(doc_id, category_id, name, label, folder_id=None, created_at="2024-01-01T00:00:00"):
    return {
        "id": doc_id,
        "categoryId": category_id,
        "folderId": folder_id,
        "name": name,
        "label": label,
        "filePath": f"files/{doc_id}",
        "docTypeId": 1,
        "isSample": False,
        "isLocked": False,
        "createdAt": created_at,
    }


def plan_for(
    source_folders,
    source_docs,
    dest_folders,
    dest_docs,
    category_ids,
    folder_ids,
    doc_ids,
    labels,
):
    return build_copy_plan(
        source_folders,
        source_docs,
        dest_folders,
        dest_docs,
        category_ids,
        folder_ids,
        doc_ids,
        YEAR,
        labels,
    )


def test_copy_allowlist_is_faculty_material_only():
    assert len(COPYABLE_LABELS) == 10
    assert is_copyable_label(COVER)
    assert is_copyable_label("Current curriculum vitae")
    assert is_copyable_label(SYLLABI)
    assert is_copyable_label("Sample assignments and assessments")
    assert is_copyable_label("Faculty Development Plan (From the last 3 years)")
    assert is_copyable_label("Self-evaluations (Forms A1 and A2)")
    assert is_copyable_label("Division + department materials")
    assert is_copyable_label(SERVICE)
    assert is_copyable_label("Service to the community")
    assert is_copyable_label("Other")
    assert not is_copyable_label("Annual Evaluations")
    assert not is_copyable_label("Annual evaluations")
    assert not is_copyable_label("MOU/LOA")
    assert not is_copyable_label("Action Plan for Faculty (Form E)")
    assert not is_copyable_label("FET recommendation letter")


def test_blocked_category_is_rejected():
    annual = doc(1, 3, "eval.pdf", "Annual evaluations")

    with pytest.raises(ValidationError, match=CANNOT_COPY):
        plan_for([], [annual], [], [], [3], [], [], {3: "Annual evaluations"})


def test_empty_selection_is_nothing_to_copy():
    with pytest.raises(NothingToCopy) as raised:
        plan_for([], [], [], [], [], [], [], {})

    assert str(raised.value) == NOTHING_SELECTED


def test_locked_current_letter_cannot_be_replaced():
    source_letter = doc(6, 6, "Letter.pdf", COVER)
    current_letter = doc(11, 6, "Old letter.pdf", COVER)
    current_letter["isLocked"] = True

    with pytest.raises(ValidationError) as raised:
        plan_for([], [source_letter], [], [current_letter], [6], [], [], {6: COVER})

    assert str(raised.value) == LETTER_LOCKED


def test_whole_category_copies_files_and_folders_without_renaming_the_category():
    committees = folder(1, 23, "Committees", SERVICE)
    minutes = doc(2, 23, "minutes.pdf", SERVICE, folder_id=1)
    letter = doc(3, 23, "letter.pdf", SERVICE)
    result = plan_for(
        [committees],
        [minutes, letter],
        [],
        [],
        [23],
        [],
        [],
        {23: SERVICE},
    )

    assert result["folders"] == [{
        "sourceId": 1,
        "categoryId": 23,
        "parentSourceId": None,
        "name": "Committees",
        "renamedFrom": None,
    }]
    copied_docs = {(item["sourceId"], item["name"], item["parentSourceId"]) for item in result["docs"]}

    assert copied_docs == {(2, "minutes.pdf", 1), (3, "letter.pdf", None)}
    assert {item["categoryId"] for item in result["docs"]} == {23}


def test_taken_folder_name_gets_a_year_suffix_and_keeps_inner_names():
    source_folder = folder(7, 18, "Fall courses", SYLLABI)
    source_file = doc(8, 18, "syllabus.pdf", SYLLABI, folder_id=7)
    dest_folder = folder(50, 18, "Fall courses", SYLLABI)
    dest_file = doc(51, 18, "syllabus.pdf", SYLLABI, folder_id=50)
    result = plan_for(
        [source_folder],
        [source_file],
        [dest_folder],
        [dest_file],
        [],
        [7],
        [],
        {18: SYLLABI},
    )

    assert result["folders"][0]["name"] == "Fall courses copied-from-2024-25-dossier"
    assert result["folders"][0]["renamedFrom"] == "Fall courses"
    assert result["docs"][0]["name"] == "syllabus.pdf"
    assert result["docs"][0]["renamedFrom"] is None
    assert result["docs"][0]["parentSourceId"] == 7


def test_taken_file_name_gets_a_year_suffix():
    source_file = doc(4, 18, "overview.pdf", SYLLABI)
    dest_file = doc(9, 18, "overview.pdf", SYLLABI)
    result = plan_for(
        [],
        [source_file],
        [],
        [dest_file],
        [],
        [],
        [4],
        {18: SYLLABI},
    )

    assert result["docs"][0]["name"] == "overview copied-from-2024-25-dossier.pdf"
    assert result["docs"][0]["renamedFrom"] == "overview.pdf"


def test_second_taken_file_name_adds_a_number():
    taken = {"overview.pdf", "overview copied-from-2024-25-dossier.pdf"}
    name, renamed_from = next_copy_name("overview.pdf", taken, YEAR, True)

    assert name == "overview copied-from-2024-25-dossier-2.pdf"
    assert renamed_from == "overview.pdf"


def test_copy_keeps_the_file_modified_time():
    source_file = doc(4, 18, "overview.pdf", SYLLABI)
    source_file["fileModifiedAt"] = "2020-05-01T00:00:00"
    result = plan_for([], [source_file], [], [], [18], [], [], {18: SYLLABI})

    assert result["docs"][0]["fileModifiedAt"] == "2020-05-01T00:00:00"


def test_cover_letter_replaces_the_current_letter():
    source_letter = doc(6, 6, "Letter.pdf", COVER)
    current_letter = doc(11, 6, "Old letter.pdf", COVER)
    result = plan_for(
        [],
        [source_letter],
        [],
        [current_letter],
        [6],
        [],
        [],
        {6: COVER},
    )

    assert result["replaceDocIds"] == [11]
    assert result["docs"][0]["name"] == "Letter.pdf"
    assert result["folders"] == []
