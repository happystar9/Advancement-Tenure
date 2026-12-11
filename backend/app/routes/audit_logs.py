from fastapi import APIRouter, Request

from app.handlers.audit.post_audit_log import handle_post_audit_log
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings, read_json_body

router = APIRouter()


@router.post("")
async def post_audit_log(request: Request):
    body = await read_json_body(request)
    req = RequestView(query=query_as_strings(request), body=body, params={})

    return await call_handler(handle_post_audit_log, req)
