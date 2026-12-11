import asyncio
import re

import pytest

from app.lib.docs import storage_location
from app.lib.docs.storage_location import faculty_storage_folder, folder_for_dossier


class FacultyTable:
    """Faculty rows and the stored folders, held the way the unique index holds them (case ignored)."""

    def __init__(self, *rows):
        self.rows = {row["id"]: dict(row) for row in rows}
        self.claims = []

    async def find(self, faculty_id):
        return self.rows.get(faculty_id)

    async def claim(self, faculty_id, folder):
        self.claims.append(folder)
        row = self.rows[faculty_id]

        if row["storage_folder"]:
            return row["storage_folder"]

        taken = {str(other["storage_folder"]).lower() for other in self.rows.values() if other["storage_folder"]}

        if folder.lower() in taken:
            return None

        row["storage_folder"] = folder

        return folder


def _jane(faculty_id, storage_folder=None):
    return {"id": faculty_id, "first_name": "Jane", "last_name": "Doe", "storage_folder": storage_folder}


@pytest.fixture
def table(monkeypatch):
    def install(*rows):
        faculty = FacultyTable(*rows)
        monkeypatch.setattr(storage_location, "find_storage_folder_row", faculty.find)
        monkeypatch.setattr(storage_location, "claim_storage_folder", faculty.claim)

        return faculty

    return install


def test_a_stored_folder_is_used_as_it_is(table):
    faculty = table(_jane(1, "Jane Doe"))

    assert asyncio.run(faculty_storage_folder(1)) == "Jane Doe"
    assert faculty.claims == []


def test_a_new_folder_is_the_name_and_a_six_digit_number(table):
    faculty = table(_jane(1))

    folder = asyncio.run(faculty_storage_folder(1))

    assert re.fullmatch(r"Jane Doe \d{6}", folder)
    assert faculty.rows[1]["storage_folder"] == folder


def test_two_people_with_the_same_name_get_different_folders(table):
    table(_jane(1), _jane(2))

    first = asyncio.run(faculty_storage_folder(1))
    second = asyncio.run(faculty_storage_folder(2))

    assert first.lower() != second.lower()


def test_a_number_someone_already_holds_is_drawn_again(table, monkeypatch):
    faculty = table(_jane(1, "Jane Doe 111111"), _jane(2))
    numbers = iter([111111, 222222])
    monkeypatch.setattr(storage_location, "random_folder_number", lambda: next(numbers))

    assert asyncio.run(faculty_storage_folder(2)) == "Jane Doe 222222"
    assert faculty.claims == ["Jane Doe 111111", "Jane Doe 222222"]


def test_a_name_change_keeps_the_same_folder(table, monkeypatch):
    faculty = table(_jane(1))
    monkeypatch.setattr(storage_location, "folder_name_chain", _no_folders)
    before = asyncio.run(folder_for_dossier({"id": 1, "firstName": "Jane", "lastName": "Doe"}))

    faculty.rows[1]["last_name"] = "Smith"
    after = asyncio.run(folder_for_dossier({"id": 1, "firstName": "Jane", "lastName": "Smith"}))

    assert after == before
    assert after.startswith("Jane Doe ")


def test_a_missing_faculty_member_has_no_folder(table):
    table()

    with pytest.raises(OSError):
        asyncio.run(faculty_storage_folder(99))


async def _no_folders(_folder_id):
    return []
