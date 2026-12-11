from app.errors import HttpError
from app.lib.docs.file_store import delete_file, save_file
from app.repositories.fet_forms.form_doc_repository import insert_form_file_doc


def require_candidate(review):
    if not review.get("candidateId"):
        raise HttpError(400, "Review has no candidate")


async def insert_upload_doc(upload, review, actor_id, category_label, file_path):
    return await insert_form_file_doc(
        candidate_faculty_id=review["candidateId"],
        actor_id=actor_id,
        category_label=category_label,
        name=upload["name"],
        doc_type=upload["docType"],
        file_path=file_path,
    )


async def store_form_upload(upload, folder, review, actor_id, category_label, doc_id=None, file_name=None):
    """Saves the uploaded file and files a new doc for it unless doc_id names one to reuse.

    The file keeps its uploaded name unless file_name is given. Returns (file_path, doc_id).
    """
    stored_name = upload["file"].originalname if file_name is None else file_name
    file_path = await save_file(upload["file"].buffer, stored_name, folder)

    if doc_id is None:
        doc_id = await insert_upload_doc(upload, review, actor_id, category_label, file_path)

    return file_path, doc_id


async def delete_replaced_file(existing, file_path):
    old_path = existing.get("file_path") if existing else None

    if old_path and old_path != file_path:
        await delete_file(old_path)


async def delete_unused_paths(removed):
    for path in (removed or {}).get("unusedPaths") or []:
        await delete_file(path)
