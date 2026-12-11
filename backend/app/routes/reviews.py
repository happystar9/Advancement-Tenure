from fastapi import APIRouter, Request

from app.handlers.docs.review_folder_handlers import (
    handle_open_review_files_folder,
    handle_open_review_folder,
    handle_open_review_section_folder,
)
from app.handlers.fet_forms.fet_workflow_handlers import handle_get_fet_workflow
from app.handlers.fet_forms.get_review_sample import handle_get_review_sample
from app.handlers.fet_forms.observation_handlers import (
    handle_get_review_observations,
    handle_post_review_observation,
)
from app.handlers.fet_forms.post_dossier_reviewed import handle_post_dossier_reviewed
from app.handlers.fet_forms.post_packet import handle_get_packet, handle_post_packet
from app.handlers.fet_forms.recommendation_letter_handlers import (
    handle_get_my_letter_review,
)
from app.handlers.table.end_review_early_handler import handle_post_end_review_early
from app.handlers.table.get_reviews import handle_get_reviews
from app.handlers.table.packet_decision_handlers import (
    handle_patch_at_forward,
    handle_patch_president_decision,
    handle_patch_provost_decision,
    handle_patch_provost_forward,
)
from app.handlers.table.patch_review_due_date import handle_patch_review_due_date
from app.handlers.table.synopsis_handlers import (
    handle_delete_synopsis,
    handle_get_synopsis,
    handle_get_synopsis_file,
    handle_post_synopsis,
    handle_put_synopsis_text,
    require_synopsis_upload,
)
from app.request_view import RequestView
from app.routes.common import (
    call_handler,
    form_text_body,
    is_upload,
    parse_multipart,
    query_as_strings,
    sharepoint_redirect,
    read_json_body,
    upload_from_file,
)
from app.routes.comprehensive_review_routes import router as comprehensive_router
from app.routes.letter_routes import router as letter_router

router = APIRouter()


@router.get("")
async def get_reviews(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_reviews, req)


@router.patch("/{reviewId}/at-forward")
async def patch_at_forward(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), body=await read_json_body(request), params={"reviewId": reviewId})
    return await call_handler(handle_patch_at_forward, req)


@router.patch("/{reviewId}/provost-forward")
async def patch_provost_forward(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    return await call_handler(handle_patch_provost_forward, req)


@router.patch("/{reviewId}/provost-decision")
async def patch_provost_decision(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    return await call_handler(handle_patch_provost_decision, req)


@router.patch("/{reviewId}/president-decision")
async def patch_president_decision(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), body=await read_json_body(request), params={"reviewId": reviewId})
    return await call_handler(handle_patch_president_decision, req)


@router.post("/{reviewId}/end-early")
async def post_end_review_early(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), body=await read_json_body(request), params={"reviewId": reviewId})
    return await call_handler(handle_post_end_review_early, req)


@router.patch("/{reviewId}/due-date")
async def patch_review_due_date(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), body=await read_json_body(request), params={"reviewId": reviewId})
    return await call_handler(handle_patch_review_due_date, req)


@router.get("/{reviewId}/synopsis")
async def get_synopsis(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    return await call_handler(handle_get_synopsis, req)


@router.delete("/{reviewId}/synopsis")
async def delete_synopsis(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    return await call_handler(handle_delete_synopsis, req)


@router.get("/{reviewId}/synopsis/file")
async def get_synopsis_file(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    return await call_handler(handle_get_synopsis_file, req)


@router.post("/{reviewId}/synopsis")
async def post_synopsis(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, require_synopsis_upload, params)
    upload = form.get("file")
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=await upload_from_file(upload) if is_upload(upload) else None,
    )
    return await call_handler(handle_post_synopsis, req)


@router.put("/{reviewId}/synopsis/text")
async def put_synopsis_text(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), body=await read_json_body(request), params={"reviewId": reviewId})
    return await call_handler(handle_put_synopsis_text, req)


@router.get("/{reviewId}/dossier-folder/sharepoint")
async def open_review_folder(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    result = await handle_open_review_folder(req)

    return sharepoint_redirect(result, "This dossier folder has not been created in SharePoint yet")


@router.get("/{reviewId}/review-folder/sharepoint")
async def open_review_files_folder(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})
    result = await handle_open_review_files_folder(req)

    return sharepoint_redirect(result, "This review folder has not been created in SharePoint yet")


@router.get("/{reviewId}/review-folder/{section}/sharepoint")
async def open_review_section_folder(reviewId: str, section: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId, "section": section})
    result = await handle_open_review_section_folder(req)

    return sharepoint_redirect(result, "This folder has not been created in SharePoint yet")


@router.get("/mine")
async def get_my_letter_review(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_my_letter_review, req)


@router.get("/{reviewId}/packet")
async def get_packet(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})

    return await call_handler(handle_get_packet, req)


@router.post("/{reviewId}/packet")
async def post_packet(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})

    return await call_handler(handle_post_packet, req)


@router.post("/{reviewId}/dossier-reviewed")
async def post_dossier_reviewed(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_dossier_reviewed, req)


router.include_router(letter_router)
router.include_router(comprehensive_router)


@router.get("/{reviewId}/fet-workflow")
async def get_fet_workflow(reviewId: str, request: Request):
    req = RequestView(query=query_as_strings(request), params={"reviewId": reviewId})

    return await call_handler(handle_get_fet_workflow, req)


@router.get("/{reviewId}/observations")
async def get_review_observations(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_get_review_observations, req)


@router.post("/{reviewId}/observations")
async def post_review_observation(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_review_observation, req)


@router.get("/{reviewId}/samples/{sampleId}/sharepoint")
async def open_review_sample(reviewId: str, sampleId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId, "sampleId": sampleId},
    )
    result = await handle_get_review_sample(req)

    return sharepoint_redirect(result, "Sample not found")
