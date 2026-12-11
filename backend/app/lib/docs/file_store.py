import asyncio
import logging
from uuid import uuid4

from app.lib.docs.graph_client import download_bytes, remove_file, upload_bytes
from app.lib.docs.graph_items import (
    ensure_folders,
    item_exists,
    list_filenames,
    list_folder_files,
    move_item,
)
from app.lib.docs.storage_location import sanitize_filename, suffixed_filename

MAX_UPLOAD_BYTES = 50 * 1024 * 1024
_MAX_NAME_TRIES = 50
# SharePoint turns an HTML file into a PDF; the HTML only lives here while it converts.
RENDER_FOLDER = "_pdf-render"

logger = logging.getLogger("app")


async def save_file(buffer, original_name, folder):
    payload = bytes(buffer)

    if len(payload) > MAX_UPLOAD_BYTES:
        raise OSError("Could not save file")

    path = await asyncio.to_thread(
        _store,
        folder,
        sanitize_filename(original_name),
        payload,
    )

    return path


async def replace_file(path, buffer):
    await asyncio.to_thread(_replace, path, bytes(buffer))


async def html_to_pdf(html):
    return await asyncio.to_thread(_convert_html, html.encode("utf-8"))


async def delete_file(filename):
    await asyncio.to_thread(remove_file, filename)


async def read_file(filename):
    return await asyncio.to_thread(download_bytes, filename)


async def list_files():
    return await asyncio.to_thread(list_filenames)


async def list_folder(folder):
    return await asyncio.to_thread(list_folder_files, folder)


async def move_file(source, dest):
    await asyncio.to_thread(move_item, source, dest)


def _store(folder, filename, payload):
    ensure_folders(folder)
    path = _unique_path(folder, filename)
    upload_bytes(path, payload)

    return path


def _replace(path, payload):
    remove_file(path)
    folder = path.rsplit("/", 1)[0] if "/" in path else ""

    if folder:
        ensure_folders(folder)

    upload_bytes(path, payload)


def _convert_html(payload):
    ensure_folders(RENDER_FOLDER)
    path = f"{RENDER_FOLDER}/{uuid4().hex}.html"
    upload_bytes(path, payload)

    try:
        return download_bytes(path, convert_to="pdf")
    finally:
        _remove_quietly(path)


def _remove_quietly(path):
    try:
        remove_file(path)
    except OSError as error:
        logger.warning("Could not remove temporary file %s: %s", path, error)


def free_path(path):
    """path, or a numbered copy of its name when a file is already there."""
    folder, filename = path.rsplit("/", 1)

    return _unique_path(folder, filename)


def _unique_path(folder, filename):
    candidate = f"{folder}/{filename}"

    if not item_exists(candidate):
        return candidate

    for number in range(2, _MAX_NAME_TRIES + 2):
        candidate = f"{folder}/{suffixed_filename(filename, number)}"

        if not item_exists(candidate):
            return candidate

    raise OSError("Could not save file")


PREVIEWABLE_TYPES = {
    "pdf",
    "png",
    "jpg",
    "jpeg",
    "gif",
    "webp",
    "svg",
    "mp3",
    "wav",
    "m4a",
    "mp4",
    "webm",
    "txt",
}


def can_preview_doc(doc_type):
    return str(doc_type or "").lower() in PREVIEWABLE_TYPES
