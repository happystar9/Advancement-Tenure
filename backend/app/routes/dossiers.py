from fastapi import APIRouter, Request

from app.handlers.dossiers.dossier_cycle_handlers import (
    handle_post_dossier_copy,
    handle_post_dossier_copy_preview,
    handle_post_dossier_cycle,
)
from app.handlers.dossiers.dossier_doc_handlers import (
    handle_delete_dossier_doc,
    handle_post_dossier_doc,
    handle_post_dossier_folder_upload,
)
from app.handlers.dossiers.dossier_folder_handlers import (
    handle_delete_dossier_folder,
    handle_post_dossier_folder,
)
from app.handlers.dossiers.dossier_handlers import (
    handle_get_dossier,
    handle_get_dossier_courses,
    handle_post_dossier_submit,
)
from app.handlers.dossiers.dossier_review_handlers import (
    handle_patch_dossier_due_extension,
    handle_post_dossier_aa_decision,
    handle_post_dossier_aa_upload,
    require_aa_upload,
)
from app.handlers.dossiers.past_dossier_handlers import (
    handle_get_past_dossier,
    handle_get_past_dossiers,
)
from app.lib.dossiers.dossier_permissions import require_dossier_upload
from app.request_view import RequestView
from app.routes.common import (
    call_handler,
    form_text_body,
    is_upload,
    parse_multipart,
    query_as_strings,
    read_json_body,
    upload_from_file,
)

router = APIRouter()


@router.get("/{facultyId}/past")
async def get_past_dossiers(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_get_past_dossiers, req)


@router.get("/{facultyId}/past/{dossierId}")
async def get_past_dossier(facultyId: str, dossierId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId, "dossierId": dossierId},
    )

    return await call_handler(handle_get_past_dossier, req)


@router.get("/{facultyId}/courses")
async def get_dossier_courses(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_get_dossier_courses, req)


@router.get("/{facultyId}")
async def get_dossier(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_get_dossier, req)


@router.post("/{facultyId}/copy/preview")
async def post_dossier_copy_preview(facultyId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_post_dossier_copy_preview, req)


@router.post("/{facultyId}/copy")
async def post_dossier_copy(facultyId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_post_dossier_copy, req)


@router.post("/{facultyId}/cycle")
async def post_dossier_cycle(facultyId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_post_dossier_cycle, req)


@router.post("/{facultyId}/submit")
async def post_dossier_submit(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_post_dossier_submit, req)


async def aa_decision(facultyId, decision, request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId, "decision": decision},
    )

    return await call_handler(handle_post_dossier_aa_decision, req)


@router.post("/{facultyId}/approve")
async def post_dossier_approve(facultyId: str, request: Request):
    return await aa_decision(facultyId, "approve", request)


@router.post("/{facultyId}/return")
async def post_dossier_return(facultyId: str, request: Request):
    return await aa_decision(facultyId, "return", request)


@router.post("/{facultyId}/undo-approval")
async def post_dossier_undo_approval(facultyId: str, request: Request):
    return await aa_decision(facultyId, "undo", request)


@router.patch("/{facultyId}/due-extension")
async def patch_dossier_due_extension(facultyId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_patch_dossier_due_extension, req)


@router.post("/{facultyId}/folders")
async def post_dossier_folder(facultyId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"facultyId": facultyId},
    )

    return await call_handler(handle_post_dossier_folder, req)


@router.post("/{facultyId}/docs")
async def post_dossier_doc(facultyId: str, request: Request):
    params = {"facultyId": facultyId}
    form = await parse_multipart(request, 50, require_dossier_upload, params)

    files = []

    for value in form.getlist("file"):
        if is_upload(value):
            files.append(await upload_from_file(value))

    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form, multi_keys=("fileModifiedAt",)),
        params=params,
        file=files[0] if files else None,
        files=files,
    )

    return await call_handler(handle_post_dossier_doc, req)


async def _post_dossier_aa_upload(facultyId, request, section_key):
    async def require_access(view):
        await require_aa_upload(view, section_key)

    params = {"facultyId": facultyId}
    form = await parse_multipart(request, 50, require_access, params)

    files = []

    for value in form.getlist("file"):
        if is_upload(value):
            files.append(await upload_from_file(value))

    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form, multi_keys=("fileModifiedAt",)),
        params=params,
        file=files[0] if files else None,
        files=files,
    )

    async def handle(view):
        return await handle_post_dossier_aa_upload(view, section_key)

    return await call_handler(handle, req)


@router.post("/{facultyId}/mou")
async def post_dossier_mou(facultyId: str, request: Request):
    return await _post_dossier_aa_upload(facultyId, request, "mou")


@router.post("/{facultyId}/annual-evaluations")
async def post_dossier_annual_evaluations(facultyId: str, request: Request):
    return await _post_dossier_aa_upload(facultyId, request, "annual-evaluations")


@router.post("/{facultyId}/action-plan")
async def post_dossier_action_plan(facultyId: str, request: Request):
    return await _post_dossier_aa_upload(facultyId, request, "action-plan")


@router.delete("/{facultyId}/docs/{docId}")
async def delete_dossier_doc(facultyId: str, docId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId, "docId": docId},
    )

    return await call_handler(handle_delete_dossier_doc, req)


@router.delete("/{facultyId}/folders/{folderId}")
async def delete_dossier_folder(facultyId: str, folderId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId, "folderId": folderId},
    )

    return await call_handler(handle_delete_dossier_folder, req)


@router.post("/{facultyId}/folder-uploads")
async def post_dossier_folder_upload(facultyId: str, request: Request):
    params = {"facultyId": facultyId}
    form = await parse_multipart(request, 50, require_dossier_upload, params)

    files = []

    for key, value in form.multi_items():
        if key == "files" and is_upload(value):
            files.append(await upload_from_file(value))

    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form, multi_keys=("relativePath", "fileModifiedAt")),
        params=params,
        files=files,
    )

    return await call_handler(handle_post_dossier_folder_upload, req)