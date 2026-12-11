"""Moves files out of a folder named only for a person (shared by two people with the same name,
or left behind by a name change) into each owner's own folder, then removes the old folder."""

import asyncio
import logging

from app.lib.docs.file_store import free_path
from app.lib.docs.graph_client import remove_file, require_config
from app.lib.docs.graph_items import item_exists, list_folder_files, move_item
from app.lib.docs.storage_location import DOSSIER, REVIEWS_ROOT, faculty_storage_folder
from app.repositories.dossiers.storage_relocation_repository import (
    find_misfiled_paths,
    has_stored_paths_under,
    requeue_faculty_reviews,
    update_stored_path,
)
from app.repositories.people.storage_folder_repository import is_storage_folder_taken

logger = logging.getLogger("app")


def owner_path(path, person):
    """The same file, under the owner's own top folder."""
    return f"{person}/{path.split('/', 1)[1]}"


def top_folder(path):
    return path.split("/", 1)[0]


def is_packet_copy(relative_path):
    """A copy of the dossier made for a review folder; it is made again at the new folder."""
    parts = relative_path.split("/")

    return len(parts) >= 4 and parts[0] == REVIEWS_ROOT and parts[2] == DOSSIER


def group_by_path(rows):
    groups = {}

    for row in rows:
        groups.setdefault(row["path"], []).append(row)

    return groups


async def relocate_storage_task():
    try:
        require_config()
    except RuntimeError:
        logger.info("SharePoint is not configured, skipping the storage folder move")
        return

    try:
        await relocate_misfiled_files()
    except Exception:
        logger.exception("Could not move files into their owners' own SharePoint folders")


async def relocate_misfiled_files():
    old_folders = set()
    faculty_ids = set()

    for path, rows in group_by_path(await find_misfiled_paths()).items():
        faculty_id = rows[0]["faculty_id"]
        person = await faculty_storage_folder(faculty_id)

        await _move_quietly(path, rows, owner_path(path, person))
        old_folders.add(top_folder(path))
        faculty_ids.add(faculty_id)

    for faculty_id in sorted(faculty_ids):
        await requeue_faculty_reviews(faculty_id)

    for folder in sorted(old_folders):
        await _remove_left_over_folder(folder)


async def _move_quietly(path, rows, dest):
    try:
        moved_to = await asyncio.to_thread(_move_to_free_path, path, dest)
    except OSError as error:
        logger.warning("Could not move %s to %s; its path was left as is: %s", path, dest, error)
        return

    if not moved_to:
        logger.warning("%s is missing from SharePoint; its path was left as is", path)
        return

    for row in rows:
        await update_stored_path(row["source"], row["row_id"], path, moved_to)


def _move_to_free_path(source, dest):
    if not item_exists(source):
        # An earlier run moved it but stopped before saving the new path.
        return dest if item_exists(dest) else None

    target = free_path(dest)
    move_item(source, target)

    return target


async def _remove_left_over_folder(folder):
    if await is_storage_folder_taken(folder) or await has_stored_paths_under(folder):
        return

    try:
        await asyncio.to_thread(_remove_if_only_copies, folder)
    except OSError as error:
        logger.warning("Could not remove the old SharePoint folder %s: %s", folder, error)


def _remove_if_only_copies(folder):
    others = [name for name in list_folder_files(folder) if not is_packet_copy(name)]

    if others:
        logger.warning("Left the old SharePoint folder %s in place: %d files in it are not in the app", folder, len(others))
        return

    # Removing the folder also removes every share on it and on the folders inside it.
    remove_file(folder)
    logger.info("Removed the old SharePoint folder %s", folder)
