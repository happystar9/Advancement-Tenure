import asyncio
from unittest.mock import AsyncMock

import pytest

from app.lib.docs import storage_relocation as relocation
from app.lib.docs.storage_relocation import group_by_path, is_packet_copy, owner_path

OWN_FOLDERS = {1: "Jane Doe 111111", 2: "Jane Doe 222222"}


def _row(faculty_id, path, source="doc", row_id=None):
    return {"source": source, "row_id": row_id or len(path), "faculty_id": faculty_id, "path": path}


def test_owner_path_keeps_everything_under_the_top_folder():
    assert owner_path("Jane Doe/Dossiers/Fall/cv.pdf", "Jane Doe 111111") == "Jane Doe 111111/Dossiers/Fall/cv.pdf"


def test_only_review_dossier_copies_count_as_packet_copies():
    assert is_packet_copy("Reviews/FET Tenure 2026/Dossier/cv.pdf")
    assert is_packet_copy("Reviews/FET Tenure 2026/Dossier/Teaching/syllabus.pdf")
    assert not is_packet_copy("Reviews/FET Tenure 2026/Letters/letter.pdf")
    assert not is_packet_copy("Dossiers/cv.pdf")
    assert not is_packet_copy("Reviews/Dossier")


def test_rows_sharing_a_path_move_together():
    rows = [_row(1, "Jane Doe/Dossiers/a.pdf", row_id=1), _row(1, "Jane Doe/Dossiers/a.pdf", row_id=2)]

    assert list(group_by_path(rows)) == ["Jane Doe/Dossiers/a.pdf"]


class SharePoint:
    def __init__(self, files):
        self.files = set(files)
        self.removed = []

    def item_exists(self, path):
        return path in self.files

    def move_item(self, source, dest):
        self.files.discard(source)
        self.files.add(dest)

    def list_folder_files(self, folder):
        prefix = f"{folder}/"

        return [path[len(prefix):] for path in sorted(self.files) if path.startswith(prefix)]

    def remove_file(self, folder):
        self.removed.append(folder)
        self.files = {path for path in self.files if not path.startswith(f"{folder}/")}


@pytest.fixture
def relocate(monkeypatch):
    def run(rows, files, taken=(), stored_under=()):
        sharepoint = SharePoint(files)
        updated = AsyncMock()
        requeued = AsyncMock()

        async def own_folder(faculty_id):
            return OWN_FOLDERS[faculty_id]

        async def is_taken(folder):
            return folder in taken

        async def has_paths(folder):
            return folder in stored_under

        for name in ("item_exists", "move_item", "list_folder_files", "remove_file"):
            monkeypatch.setattr(relocation, name, getattr(sharepoint, name))

        monkeypatch.setattr(relocation, "free_path", lambda path: f"{path}.2" if sharepoint.item_exists(path) else path)
        monkeypatch.setattr(relocation, "find_misfiled_paths", AsyncMock(return_value=rows))
        monkeypatch.setattr(relocation, "faculty_storage_folder", own_folder)
        monkeypatch.setattr(relocation, "update_stored_path", updated)
        monkeypatch.setattr(relocation, "requeue_faculty_reviews", requeued)
        monkeypatch.setattr(relocation, "is_storage_folder_taken", is_taken)
        monkeypatch.setattr(relocation, "has_stored_paths_under", has_paths)

        asyncio.run(relocation.relocate_misfiled_files())

        return sharepoint, updated, requeued

    return run


def test_two_people_sharing_a_folder_each_get_their_own_files(relocate):
    rows = [
        _row(1, "Jane Doe/Dossiers/cv.pdf", row_id=10),
        _row(2, "Jane Doe/Dossiers/cv (2).pdf", row_id=11),
        _row(2, "Jane Doe/Reviews/FET Tenure 2026/Letters/letter.pdf", source="comprehensive", row_id=3),
    ]
    files = [row["path"] for row in rows] + ["Jane Doe/Reviews/FET Tenure 2026/Dossier/cv.pdf"]

    sharepoint, updated, requeued = relocate(rows, files)

    assert sharepoint.files == {
        "Jane Doe 111111/Dossiers/cv.pdf",
        "Jane Doe 222222/Dossiers/cv (2).pdf",
        "Jane Doe 222222/Reviews/FET Tenure 2026/Letters/letter.pdf",
    }
    updated.assert_any_await("doc", 10, "Jane Doe/Dossiers/cv.pdf", "Jane Doe 111111/Dossiers/cv.pdf")
    updated.assert_any_await(
        "comprehensive", 3,
        "Jane Doe/Reviews/FET Tenure 2026/Letters/letter.pdf",
        "Jane Doe 222222/Reviews/FET Tenure 2026/Letters/letter.pdf",
    )
    assert [call.args for call in requeued.await_args_list] == [(1,), (2,)]
    assert sharepoint.removed == ["Jane Doe"]


def test_a_file_already_at_the_destination_gets_a_new_name(relocate):
    rows = [_row(1, "Jane Doe/Dossiers/cv.pdf", row_id=10)]

    sharepoint, updated, _requeued = relocate(rows, ["Jane Doe/Dossiers/cv.pdf", "Jane Doe 111111/Dossiers/cv.pdf"])

    assert "Jane Doe 111111/Dossiers/cv.pdf.2" in sharepoint.files
    updated.assert_awaited_once_with("doc", 10, "Jane Doe/Dossiers/cv.pdf", "Jane Doe 111111/Dossiers/cv.pdf.2")


def test_a_file_moved_on_an_earlier_run_only_updates_its_path(relocate):
    rows = [_row(1, "Jane Doe/Dossiers/cv.pdf", row_id=10)]

    sharepoint, updated, _requeued = relocate(rows, ["Jane Doe 111111/Dossiers/cv.pdf"])

    assert sharepoint.files == {"Jane Doe 111111/Dossiers/cv.pdf"}
    updated.assert_awaited_once_with("doc", 10, "Jane Doe/Dossiers/cv.pdf", "Jane Doe 111111/Dossiers/cv.pdf")


def test_a_file_missing_from_sharepoint_keeps_its_path(relocate):
    _sharepoint, updated, _requeued = relocate([_row(1, "Jane Doe/Dossiers/gone.pdf")], [])

    updated.assert_not_awaited()


def test_an_old_folder_with_files_the_app_does_not_know_is_kept(relocate):
    rows = [_row(1, "Jane Doe/Dossiers/cv.pdf")]

    sharepoint, _updated, _requeued = relocate(rows, ["Jane Doe/Dossiers/cv.pdf", "Jane Doe/notes.txt"])

    assert sharepoint.removed == []
    assert "Jane Doe/notes.txt" in sharepoint.files


def test_an_old_folder_someone_now_owns_or_still_uses_is_kept(relocate):
    rows = [_row(1, "Jane Doe/Dossiers/cv.pdf")]

    assert relocate(rows, ["Jane Doe/Dossiers/cv.pdf"], taken={"Jane Doe"})[0].removed == []
    assert relocate(rows, ["Jane Doe/Dossiers/cv.pdf"], stored_under={"Jane Doe"})[0].removed == []
