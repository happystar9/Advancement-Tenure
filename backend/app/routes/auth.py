from fastapi import APIRouter, Request

from app.handlers.auth.session_handlers import handle_get_me, handle_post_role
from app.lib.auth.login_redirect import finish_login, logout, start_login
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings, read_json_body

router = APIRouter()


@router.get("/login")
async def login():
    return start_login()


@router.get("/callback")
async def callback(request: Request):
    return await finish_login(request)


@router.get("/logout")
async def log_out(request: Request):
    return await logout(request)


@router.get("/me")
async def get_me(request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(query=query_as_strings(request), params={}, identity=identity)

    return await call_handler(handle_get_me, req)


@router.post("/role")
async def post_role(request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(
        query=query_as_strings(request),
        body=await read_json_body(request),
        params={},
        identity=identity,
        session_id=getattr(request.state, "session_id", None),
    )

    return await call_handler(handle_post_role, req)
