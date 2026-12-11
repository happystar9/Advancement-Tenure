"""Each faculty member's SharePoint folder, stored once, against a real Postgres."""

import re
from pathlib import Path

import pytest

from app.db import query
from app.lib.docs.storage_location import faculty_storage_folder
from app.repositories.dossiers.storage_relocation_repository import (
    find_misfiled_paths,
    has_stored_paths_under,
    update_stored_path,
)
from app.repositories.people.storage_folder_repository import claim_storage_folder, is_storage_folder_taken
from tests.integration.factories import make_faculty

pytestmark = pytest.mark.integration


async def add_doc(faculty_id, file_path):
    result = await query(
        """INSERT INTO doc (doctype_id, category_id, faculty_id, name, file_path,
                            created_by_faculty_id, updated_by_faculty_id)
           VALUES ((SELECT id FROM doc_type WHERE type = 'pdf'), (SELECT MIN(id) FROM dossier_category),
                   $1, 'cv.pdf', $2, $1, $1)
           RETURNING id""",
        [faculty_id, file_path],
    )

    return result.rows[0]["id"]


def test_two_people_with_the_same_name_get_their_own_folders(run):
    async def scenario():
        first = await make_faculty("Jane", "Doe")
        second = await make_faculty("Jane", "Doe")

        return await faculty_storage_folder(first), await faculty_storage_folder(second)

    first, second = run(scenario)

    assert re.fullmatch(r"Jane Doe \d{6}", first)
    assert re.fullmatch(r"Jane Doe \d{6}", second)
    assert first != second


def test_a_name_change_keeps_the_stored_folder(run):
    async def scenario():
        faculty_id = await make_faculty("Jane", "Doe")
        before = await faculty_storage_folder(faculty_id)
        await query("UPDATE faculty SET last_name = 'Smith' WHERE id = $1", [faculty_id])

        return before, await faculty_storage_folder(faculty_id)

    before, after = run(scenario)

    assert after == before


def test_a_folder_someone_holds_cannot_be_claimed_in_any_case(run):
    async def scenario():
        holder = await make_faculty("Jane", "Doe")
        other = await make_faculty("Jane", "Doe")
        await claim_storage_folder(holder, "Jane Doe 123456")

        return (
            await claim_storage_folder(other, "JANE DOE 123456"),
            await is_storage_folder_taken("jane doe 123456"),
            await claim_storage_folder(holder, "Jane Doe 999999"),
        )

    refused, is_taken, kept = run(scenario)

    assert refused is None
    assert is_taken is True
    assert kept == "Jane Doe 123456"


def test_misfiled_paths_are_the_ones_outside_the_owners_folder(run):
    async def scenario():
        jane = await make_faculty("Jane", "Doe")
        other = await make_faculty("Jane", "Doe")
        await claim_storage_folder(jane, "Jane Doe 111111")
        filed = await add_doc(jane, "Jane Doe 111111/Dossiers/cv.pdf")
        shared_name = await add_doc(jane, "Jane Doe/Dossiers/old.pdf")
        not_yet_assigned = await add_doc(other, "Jane Doe/Dossiers/cv (2).pdf")
        await add_doc(jane, "seed/flyer.pdf")
        await add_doc(other, "seed/flyer.pdf")
        misfiled = {row["row_id"] for row in await find_misfiled_paths()}

        await update_stored_path("doc", shared_name, "Jane Doe/Dossiers/old.pdf", "Jane Doe 111111/Dossiers/old.pdf")

        return filed, shared_name, not_yet_assigned, misfiled, await has_stored_paths_under("jane doe")

    filed, shared_name, not_yet_assigned, misfiled, is_still_used = run(scenario)

    assert misfiled == {shared_name, not_yet_assigned}
    assert filed not in misfiled
    assert is_still_used is True


BACKFILL_MIGRATION = Path(__file__).resolve().parents[2] / "db" / "migrations" / "20261204222917_add_faculty_storage_folder.sql"


def backfill_sql():
    """The migration's backfill statement, so it can run again over rows a test adds."""
    text = BACKFILL_MIGRATION.read_text()
    start = text.index("WITH owned_path AS")

    return text[start:text.index(";", start)]


def test_the_backfill_keeps_a_folder_only_its_owner_uses(run):
    async def scenario():
        ada = await make_faculty("Ada", "Lovelace")
        first_jane = await make_faculty("Jane", "Doe")
        second_jane = await make_faculty("Jane", "Doe")
        renamed = await make_faculty("Robert", "Ray")
        no_files = await make_faculty("Cal", "Poe")
        await add_doc(ada, "Ada Lovelace/Dossiers/cv.pdf")
        await add_doc(ada, "Ada Lovelace/Dossiers/Fall/syllabus.pdf")
        await add_doc(first_jane, "Jane Doe/Dossiers/cv.pdf")
        await add_doc(second_jane, "Jane Doe/Dossiers/cv (2).pdf")
        await add_doc(renamed, "Bob Ray/Dossiers/cv.pdf")
        await add_doc(renamed, "Robert Ray/Dossiers/cv.pdf")
        await query(backfill_sql())
        people = [ada, first_jane, second_jane, renamed, no_files]
        result = await query("SELECT id, storage_folder FROM faculty WHERE id = ANY($1)", [people])
        stored = {row["id"]: row["storage_folder"] for row in result.rows}

        return [stored[person] for person in people]

    assert run(scenario) == ["Ada Lovelace", None, None, None, None]
