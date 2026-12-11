import logging

from app.lib.docs.file_store import delete_file, html_to_pdf, replace_file, save_file
from app.lib.fet_forms.form_pdf_html import html_digest
from app.repositories.fet_forms.form_pdf_repository import (
    claim_pdf_path,
    clear_pdf_state,
    find_pdf_state,
    save_pdf_hash,
)

logger = logging.getLogger("app")


async def publish_form_pdf(target, row_id, html, folder, file_name):
    digest = html_digest(html)
    state = await find_pdf_state(target, row_id)

    if state["path"] and state["hash"] == digest:
        return

    pdf = await html_to_pdf(html)

    if state["path"]:
        await _replace_pdf(target, row_id, state["path"], pdf, digest)
        return

    path = await save_file(pdf, file_name, folder)

    if await claim_pdf_path(target, row_id, path, digest):
        return

    # Another request saved this form's PDF first; replace that copy instead of keeping two.
    await delete_file(path)
    state = await find_pdf_state(target, row_id)

    if state["path"]:
        await _replace_pdf(target, row_id, state["path"], pdf, digest)


async def remove_form_pdf(target, row_id):
    state = await find_pdf_state(target, row_id)

    if not state["path"]:
        return

    if await clear_pdf_state(target, row_id, state["path"]):
        await delete_file(state["path"])


async def refresh_quietly(refresh, *args):
    try:
        await refresh(*args)
    except Exception:
        logger.exception("Could not save a form PDF to SharePoint")


async def _replace_pdf(target, row_id, path, pdf, digest):
    # Clear the hash first so a replace that fails partway is retried on the next save.
    await save_pdf_hash(target, row_id, path, None)
    await replace_file(path, pdf)
    await save_pdf_hash(target, row_id, path, digest)
