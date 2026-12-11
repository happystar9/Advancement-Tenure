from fastapi import APIRouter, Request

from app.errors import HttpError
from app.handlers.people.advancement_preference_handlers import (
    handle_get_advancement_preference,
    handle_put_advancement_preference,
)
from app.handlers.people.faculty_record_handlers import (
    handle_get_faculty_record,
    handle_patch_faculty_record,
    handle_post_faculty_record_preview,
    handle_post_faculty_record_revert,
)
from app.handlers.table.get_faculty import handle_get_faculty
from app.lib.auth.acting import acting_from_request
from app.lib.dossiers.dossier_permissions import can_edit_dossier
from app.lib.request_ids import parse_positive_int
from app.repositories.dossiers.dossier_lookup import mark_training_complete
from app.request_view import RequestView
from app.routes.common import (
    call_handler,
    json_ok_response,
    query_as_strings,
    read_json_body,
)

router = APIRouter()

@router.put("/{facultyId}/training-completed")
async def complete_training(facultyId: str, request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(query=query_as_strings(request), params={"facultyId": facultyId}, identity=identity)
    faculty_id = parse_positive_int(facultyId)
    acting = acting_from_request(req)

    if not faculty_id or not can_edit_dossier(acting["role_name"], acting["faculty_id"], faculty_id):
        raise HttpError(403, "Only that faculty member or an admin can complete training")

    await mark_training_complete(facultyId)

    return json_ok_response(200, {"trainingCompleted": True})


@router.get("")
async def get_faculty(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_faculty, req)


@router.get("/{facultyId}/advancement-preference")
async def get_advancement_preference(facultyId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"facultyId": facultyId})
    return await call_handler(handle_get_advancement_preference, req)


@router.put("/{facultyId}/advancement-preference")
async def put_advancement_preference(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request), params={"facultyId": facultyId},
        body=await read_json_body(request),
    )
    return await call_handler(handle_put_advancement_preference, req)


@router.get("/{facultyId}/record")
async def get_faculty_record(facultyId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"facultyId": facultyId})
    return await call_handler(handle_get_faculty_record, req)


@router.patch("/{facultyId}/record")
async def patch_faculty_record(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request), params={"facultyId": facultyId},
        body=await read_json_body(request),
    )
    return await call_handler(handle_patch_faculty_record, req)


@router.post("/{facultyId}/record/preview")
async def preview_faculty_record_clock(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request), params={"facultyId": facultyId},
        body=await read_json_body(request),
    )
    return await call_handler(handle_post_faculty_record_preview, req)


@router.post("/{facultyId}/record/revert")
async def revert_faculty_record_field(facultyId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request), params={"facultyId": facultyId},
        body=await read_json_body(request),
    )
    return await call_handler(handle_post_faculty_record_revert, req)
