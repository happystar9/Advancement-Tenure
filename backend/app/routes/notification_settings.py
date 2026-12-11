from fastapi import APIRouter, Request

from app.handlers.email.email_settings_handlers import handle_get_my_email_preference, handle_put_my_email_preference
from app.request_view import RequestView
from app.routes.common import call_handler, read_json_body

router = APIRouter()


@router.get("")
async def get_my_email_preference(request: Request):
    req = RequestView(params={}, identity=getattr(request.state, "identity", None))

    return await call_handler(handle_get_my_email_preference, req)


@router.put("")
async def put_my_email_preference(request: Request):
    req = RequestView(params={}, body=await read_json_body(request), identity=getattr(request.state, "identity", None))

    return await call_handler(handle_put_my_email_preference, req)
