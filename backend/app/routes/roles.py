from fastapi import APIRouter, Request

from app.handlers.roles.get_roles import handle_get_roles
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings

router = APIRouter()


@router.get("")
async def get_roles(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_roles, req)
