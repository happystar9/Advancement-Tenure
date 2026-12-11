from fastapi import APIRouter, Request

from app.handlers.fet_forms.additional_comprehensive_review_handlers import (
    handle_delete_additional_comprehensive_review,
    handle_post_additional_comprehensive_review_file,
    handle_post_additional_comprehensive_review_submit,
    handle_put_additional_comprehensive_review,
    require_additional_comprehensive_review_upload,
)
from app.handlers.fet_forms.comprehensive_review_handlers import (
    handle_delete_comprehensive_review_file,
    handle_get_comprehensive_review,
    handle_post_comprehensive_review_file,
    handle_post_comprehensive_review_reopen,
    handle_post_comprehensive_review_submit,
    handle_put_comprehensive_review,
    require_comprehensive_review_upload,
)
from app.handlers.fet_forms.post_form_d_acknowledgment import (
    handle_post_form_d_acknowledgment,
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


@router.get("/{reviewId}/comprehensive-review")
async def get_comprehensive_review(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_get_comprehensive_review, req)


@router.put("/{reviewId}/comprehensive-review")
async def put_comprehensive_review(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_put_comprehensive_review, req)


@router.post("/{reviewId}/comprehensive-review/file")
async def post_comprehensive_review_file(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, require_comprehensive_review_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_comprehensive_review_file, req)


@router.post("/{reviewId}/comprehensive-review/submit")
async def post_comprehensive_review_submit(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_comprehensive_review_submit, req)


@router.post("/{reviewId}/comprehensive-review/acknowledgment")
async def post_form_d_acknowledgment(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_form_d_acknowledgment, req)


@router.post("/{reviewId}/comprehensive-review/reopen")
async def post_comprehensive_review_reopen(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_comprehensive_review_reopen, req)


@router.put("/{reviewId}/comprehensive-review/additional")
async def put_additional_comprehensive_review(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_put_additional_comprehensive_review, req)


@router.post("/{reviewId}/comprehensive-review/additional/file")
async def post_additional_comprehensive_review_file(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, require_additional_comprehensive_review_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_additional_comprehensive_review_file, req)


@router.post("/{reviewId}/comprehensive-review/additional/submit")
async def post_additional_comprehensive_review_submit(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_additional_comprehensive_review_submit, req)


@router.delete("/{reviewId}/comprehensive-review/file")
async def delete_comprehensive_review_file(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_delete_comprehensive_review_file, req)


@router.delete("/{reviewId}/comprehensive-review/additional")
async def delete_additional_comprehensive_review(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_delete_additional_comprehensive_review, req)
