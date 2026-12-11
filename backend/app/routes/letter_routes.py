from fastapi import APIRouter, Request

from app.handlers.fet_forms.letter_dissent_handlers import (
    handle_delete_letter_dissent,
    handle_post_letter_dissent,
    open_letter_dissent_upload,
)
from app.handlers.fet_forms.letter_response_handlers import (
    handle_delete_letter_response_file,
    handle_get_letter_responses,
    handle_post_letter_response_file,
    handle_post_letter_response_submit,
    handle_put_letter_response,
    open_letter_response_upload,
)
from app.handlers.fet_forms.recommendation_letter_handlers import (
    handle_delete_recommendation_letter,
    handle_get_recommendation_letter,
    handle_post_letter_agreement,
    handle_post_letter_share,
    handle_post_recommendation_letter_file,
    open_recommendation_letter_upload,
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


@router.get("/{reviewId}/letter-responses")
async def get_letter_responses(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_get_letter_responses, req)


@router.put("/{reviewId}/letter-responses")
async def put_letter_response(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_put_letter_response, req)


@router.post("/{reviewId}/letter-responses/submit")
async def post_letter_response_submit(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_letter_response_submit, req)


@router.post("/{reviewId}/letter-responses/file")
async def post_letter_response_file(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, open_letter_response_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_letter_response_file, req)


@router.delete("/{reviewId}/letter-responses/file/{docId}")
async def delete_letter_response_file(reviewId: str, docId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId, "docId": docId},
    )

    return await call_handler(handle_delete_letter_response_file, req)


@router.get("/{reviewId}/recommendation-letter")
async def get_recommendation_letter(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_get_recommendation_letter, req)


@router.post("/{reviewId}/recommendation-letter/file")
async def post_recommendation_letter_file(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, open_recommendation_letter_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_recommendation_letter_file, req)


@router.delete("/{reviewId}/recommendation-letter/file")
async def delete_recommendation_letter_file(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_delete_recommendation_letter, req)


@router.post("/{reviewId}/recommendation-letter/agreement")
async def post_letter_agreement(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_letter_agreement, req)


@router.post("/{reviewId}/recommendation-letter/share")
async def post_letter_share(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_post_letter_share, req)


@router.post("/{reviewId}/recommendation-letter/dissent")
async def post_letter_dissent(reviewId: str, request: Request):
    params = {"reviewId": reviewId}
    form = await parse_multipart(request, 1, open_letter_dissent_upload, params)

    upload = form.get("file")
    file_data = await upload_from_file(upload) if is_upload(upload) else None
    req = RequestView(
        query=query_as_strings(request),
        body=form_text_body(form),
        params=params,
        file=file_data,
    )

    return await call_handler(handle_post_letter_dissent, req)


@router.delete("/{reviewId}/recommendation-letter/dissent")
async def delete_letter_dissent(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_delete_letter_dissent, req)
