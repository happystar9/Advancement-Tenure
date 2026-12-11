from app.repositories.dossiers.dossier_rows import to_doc


def doc_row(is_from_academic_affairs):
    return {
        "id": 1,
        "name": "MOU 2026",
        "doc_type": "pdf",
        "category_id": 3,
        "created_at": "2026-11-05T00:00:00Z",
        "is_submitted": False,
        "is_locked": False,
        "first_name": "Casey",
        "last_name": "Faculty",
        "is_from_academic_affairs": is_from_academic_affairs,
    }


def test_academic_affairs_uploads_are_labeled_academic_affairs():
    doc = to_doc(doc_row(True))

    assert doc["uploadedBy"] == "Academic Affairs"
    assert doc["isFromAcademicAffairs"] is True


def test_other_files_keep_the_uploader_name():
    doc = to_doc(doc_row(False))

    assert doc["uploadedBy"] == "Casey Faculty"
    assert doc["isFromAcademicAffairs"] is False
