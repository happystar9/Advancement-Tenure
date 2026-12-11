import asyncio
from datetime import date
from unittest.mock import AsyncMock

import pytest

from app.lib.docs import packet_dossier
from app.lib.docs.graph_error import GraphError
from app.lib.docs.packet_dossier import (
    copy_dossier_to_review,
    copy_finished_dossier,
    packet_dossier_path,
    remove_dossier_copies,
)

PERSON = "Jane Doe"
STAMPED = "Jane Doe/Dossiers/FET Tenure 2026"
TARGET = "Jane Doe/Reviews/FET Tenure 2026/Dossier"
REVIEW = {
    "review_id": 9,
    "dossier_id": 5,
    "date_started": date(2026, 8, 20),
    "review_type": "tenure",
    "faculty_id": 4,
}


def test_current_dossier_files_keep_their_subfolders():
    path = packet_dossier_path("Jane Doe/Dossiers/Teaching/syllabus.pdf", PERSON, STAMPED, TARGET)

    assert path == f"{TARGET}/Teaching/syllabus.pdf"


def test_stamped_dossier_files_drop_the_stamped_folder():
    path = packet_dossier_path(f"{STAMPED}/Teaching/syllabus.pdf", PERSON, STAMPED, TARGET)

    assert path == f"{TARGET}/Teaching/syllabus.pdf"


def test_files_already_in_the_review_folder_are_not_copied():
    path = "Jane Doe/Reviews/FET Tenure 2026/Course observations/form-c.pdf"

    assert packet_dossier_path(path, PERSON, STAMPED, TARGET) is None
    assert packet_dossier_path("", PERSON, STAMPED, TARGET) is None


class SharePoint:
    def __init__(self, existing=(), missing=(), failing=()):
        self.existing = set(existing)
        self.missing = set(missing)
        self.failing = set(failing)
        self.uploaded = []
        self.removed = []

    def item_exists(self, path):
        return path in self.existing

    def download_bytes(self, path):
        if path in self.missing:
            raise GraphError("File not found: HTTP 404", status=404)

        if path in self.failing:
            raise GraphError("File not found: HTTP 503", status=503)

        return b"file"

    def upload_bytes(self, path, payload):
        self.uploaded.append(path)

    def remove_file(self, path):
        self.removed.append(path)


@pytest.fixture
def setup(monkeypatch):
    def install(paths, review=REVIEW, **sharepoint_options):
        sharepoint = SharePoint(**sharepoint_options)
        marked = AsyncMock()

        monkeypatch.setattr(packet_dossier, "find_review_to_copy", AsyncMock(return_value=review))
        monkeypatch.setattr(packet_dossier, "find_reviews_to_copy", AsyncMock(return_value=[review] if review else []))
        monkeypatch.setattr(packet_dossier, "clear_dossier_copies", AsyncMock(return_value=[review] if review else []))
        monkeypatch.setattr(packet_dossier, "remove_file", sharepoint.remove_file)
        monkeypatch.setattr(packet_dossier, "find_dossier_file_paths", AsyncMock(return_value=paths))
        monkeypatch.setattr(packet_dossier, "mark_dossier_copied", marked)
        monkeypatch.setattr(packet_dossier, "item_exists", sharepoint.item_exists)
        monkeypatch.setattr(packet_dossier, "download_bytes", sharepoint.download_bytes)
        monkeypatch.setattr(packet_dossier, "upload_bytes", sharepoint.upload_bytes)
        monkeypatch.setattr(packet_dossier, "ensure_folders", lambda folder: None)
        monkeypatch.setattr(packet_dossier, "faculty_storage_folder", AsyncMock(return_value=PERSON))

        return sharepoint, marked

    return install


def test_copies_the_dossier_into_the_review_folder_once(setup):
    sharepoint, marked = setup([
        "Jane Doe/Dossiers/Teaching/syllabus.pdf",
        "Jane Doe/Reviews/FET Tenure 2026/Letters/letter.pdf",
    ])

    asyncio.run(copy_dossier_to_review(9))

    assert sharepoint.uploaded == [f"{TARGET}/Teaching/syllabus.pdf"]
    marked.assert_awaited_once_with(9)


def test_a_resumed_copy_skips_files_already_copied(setup):
    sharepoint, _marked = setup(
        ["Jane Doe/Dossiers/a.pdf", "Jane Doe/Dossiers/b.pdf"],
        existing={f"{TARGET}/a.pdf"},
    )

    asyncio.run(copy_dossier_to_review(9))

    assert sharepoint.uploaded == [f"{TARGET}/b.pdf"]


def test_a_missing_source_file_is_skipped(setup):
    sharepoint, marked = setup(
        ["Jane Doe/Dossiers/gone.pdf", "Jane Doe/Dossiers/b.pdf"],
        missing={"Jane Doe/Dossiers/gone.pdf"},
    )

    asyncio.run(copy_dossier_to_review(9))

    assert sharepoint.uploaded == [f"{TARGET}/b.pdf"]
    marked.assert_awaited_once()


def test_a_sharepoint_outage_leaves_the_copy_to_retry(setup):
    _sharepoint, marked = setup(["Jane Doe/Dossiers/a.pdf"], failing={"Jane Doe/Dossiers/a.pdf"})

    with pytest.raises(OSError):
        asyncio.run(copy_dossier_to_review(9))

    marked.assert_not_awaited()


def test_nothing_is_copied_before_approval_or_after_it_is_copied(setup):
    sharepoint, marked = setup(["Jane Doe/Dossiers/a.pdf"], review=None)

    asyncio.run(copy_dossier_to_review(9))

    assert sharepoint.uploaded == []
    marked.assert_not_awaited()


def test_an_approved_dossier_is_copied_into_each_of_its_reviews(setup):
    sharepoint, marked = setup(["Jane Doe/Dossiers/Teaching/syllabus.pdf"])

    asyncio.run(copy_finished_dossier(5))

    assert sharepoint.uploaded == [f"{TARGET}/Teaching/syllabus.pdf"]
    marked.assert_awaited_once_with(9)


def test_undoing_approval_removes_the_copied_dossier_folder(setup):
    sharepoint, _marked = setup([])

    asyncio.run(remove_dossier_copies(5))

    assert sharepoint.removed == [TARGET]
