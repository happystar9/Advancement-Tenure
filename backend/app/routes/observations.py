from fastapi import APIRouter, Request

from app.handlers.fet_forms.observation_evidence_handlers import (
    handle_delete_observation_evidence,
    handle_post_observation_evidence,
    require_observation_evidence_upload,
)
from app.handlers.fet_forms.observation_handlers import (
    handle_delete_observation,
    handle_patch_observation,
    handle_post_observation_file,
    handle_post_observation_submit,
    require_observation_file_upload,
)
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


@router.patch("/{id}")
async def patch_observation(id: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"id": id},
    )

    return await call_handler(handle_patch_observation, req)


@router.delete("/{id}")
async def delete_observation(id: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"id": id},
    )

    return await call_handler(handle_delete_observation, req)


@router.post("/{id}/file")
async def post_observation_file(id: str, request: Request):
    params = {"id": id}
    form = await parse_multipart(request, 1, require_observation_file_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_observation_file, req)


@router.post("/{id}/evidence")
async def post_observation_evidence(id: str, request: Request):
    params = {"id": id}
    form = await parse_multipart(request, 1, require_observation_evidence_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_observation_evidence, req)


@router.delete("/{id}/evidence/{evidenceId}")
async def delete_observation_evidence(id: str, evidenceId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"id": id, "evidenceId": evidenceId},
    )

    return await call_handler(handle_delete_observation_evidence, req)


@router.post("/{id}/submit")
async def post_observation_submit(id: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"id": id},
    )

    return await call_handler(handle_post_observation_submit, req)
