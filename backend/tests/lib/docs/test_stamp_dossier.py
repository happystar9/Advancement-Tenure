import asyncio
from unittest.mock import AsyncMock, MagicMock

from app.lib.docs import stamp_dossier

OLD_PATH = "dossiers/Parker, Laura/current/cv.pdf"
NEW_PATH = "dossiers/Parker, Laura/2026 tenure/cv.pdf"


def stub_storage(monkeypatch, *, move_error=None, is_at_new_path=False):
    move = MagicMock(side_effect=move_error)
    query = AsyncMock()

    monkeypatch.setattr(stamp_dossier, "relocated_dossier_path", lambda *_args: NEW_PATH)
    monkeypatch.setattr(stamp_dossier, "move_item", move)
    monkeypatch.setattr(stamp_dossier, "item_exists", MagicMock(return_value=is_at_new_path))
    monkeypatch.setattr(stamp_dossier, "query", query)

    return move, query


def move_doc():
    row = {"id": 5, "file_path": OLD_PATH}

    asyncio.run(stamp_dossier._move_doc(row, "Parker, Laura", "2026 tenure"))


def test_moved_file_updates_its_stored_path(monkeypatch):
    move, query = stub_storage(monkeypatch)

    move_doc()

    move.assert_called_once_with(OLD_PATH, NEW_PATH)
    assert query.call_args.args[1] == [NEW_PATH, 5]


def test_file_already_moved_catches_up_its_stored_path(monkeypatch):
    _move, query = stub_storage(monkeypatch, move_error=OSError("File not found"), is_at_new_path=True)

    move_doc()

    assert query.call_args.args[1] == [NEW_PATH, 5]


def test_missing_file_leaves_its_stored_path(monkeypatch):
    _move, query = stub_storage(monkeypatch, move_error=OSError("File not found"), is_at_new_path=False)

    move_doc()

    query.assert_not_called()


def test_file_sharepoint_will_not_move_leaves_its_stored_path(monkeypatch):
    _move, query = stub_storage(monkeypatch, move_error=OSError("Could not move file: HTTP 409"))
    row = {"id": 5, "file_path": OLD_PATH}

    asyncio.run(stamp_dossier._move_doc_quietly(row, "Parker, Laura", "2026 tenure"))

    query.assert_not_called()
