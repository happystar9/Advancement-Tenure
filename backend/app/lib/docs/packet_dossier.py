import asyncio
import logging

from app.lib.docs.graph_client import download_bytes, remove_file, upload_bytes
from app.lib.docs.graph_items import ensure_folders, item_exists
from app.lib.docs.storage_location import (
    DOSSIER,
    faculty_storage_folder,
    review_section_folder,
    stamped_dossier_folder,
)
from app.repositories.dossiers.packet_dossier_repository import (
    clear_dossier_copies,
    find_dossier_file_paths,
    find_review_to_copy,
    find_reviews_to_copy,
    mark_dossier_copied,
)

logger = logging.getLogger("app")


async def copy_finished_dossier(dossier_id):
    for review in await find_reviews_to_copy(dossier_id):
        await _copy_into_review(review)


async def copy_dossier_to_review(review_id):
    review = await find_review_to_copy(review_id)

    if review:
        await _copy_into_review(review)


async def remove_dossier_copies(dossier_id):
    for review in await clear_dossier_copies(dossier_id):
        await asyncio.to_thread(remove_file, await _target_folder(review))


async def copy_finished_dossier_quietly(dossier_id):
    try:
        await copy_finished_dossier(dossier_id)
    except Exception:
        logger.exception("Could not copy dossier %s into its review folder", dossier_id)


async def copy_dossier_quietly(review_id):
    try:
        await copy_dossier_to_review(review_id)
    except Exception:
        logger.exception("Could not copy the dossier into the review folder for review %s", review_id)


async def remove_dossier_copies_quietly(dossier_id):
    try:
        await remove_dossier_copies(dossier_id)
    except Exception:
        logger.exception("Could not remove the review folder copy of dossier %s", dossier_id)


def packet_dossier_path(file_path, person, stamped_folder, target_folder):
    path = str(file_path or "").replace("\\", "/").strip("/")

    # Files already filed under the review (FET form uploads) are in the packet as they are.
    for prefix in (f"{stamped_folder}/", f"{person}/Dossiers/"):
        if path.startswith(prefix) and len(path) > len(prefix):
            return f"{target_folder}/{path[len(prefix):]}"

    return None


async def _copy_into_review(review):
    person = await faculty_storage_folder(review["faculty_id"])
    stamped = stamped_dossier_folder(person, review["review_type"], review["date_started"])
    target = await _target_folder(review)

    for source in await find_dossier_file_paths(review["dossier_id"]):
        dest = packet_dossier_path(source, person, stamped, target)

        if dest:
            await asyncio.to_thread(_copy_file, source, dest)

    await mark_dossier_copied(review["review_id"])


async def _target_folder(review):
    return review_section_folder(
        await faculty_storage_folder(review["faculty_id"]),
        review["review_type"],
        review["date_started"],
        DOSSIER,
    )


def _copy_file(source, dest):
    # A copy that stopped partway resumes here; files it already copied are left alone.
    if item_exists(dest):
        return

    try:
        payload = download_bytes(source)
    except OSError as error:
        if getattr(error, "status", None) != 404:
            raise

        logger.warning("Dossier file %s is missing from SharePoint; it was not copied to the review folder", source)
        return

    ensure_folders(dest.rsplit("/", 1)[0])
    upload_bytes(dest, payload)
