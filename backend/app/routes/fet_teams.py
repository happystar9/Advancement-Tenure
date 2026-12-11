from fastapi import APIRouter, Request

from app.handlers.fet_teams.fet_team_handlers import (
    handle_delete_fet_team,
    handle_get_fet_teams,
    handle_patch_fet_team,
    handle_post_fet_team,
)
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings, read_json_body

router = APIRouter()


@router.get("")
async def get_fet_teams(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_fet_teams, req)


@router.post("")
async def post_fet_team(request: Request):
    body = await read_json_body(request)
    req = RequestView(query=query_as_strings(request), body=body, params={})

    return await call_handler(handle_post_fet_team, req)


@router.patch("/{reviewId}")
async def patch_fet_team(reviewId: str, request: Request):
    body = await read_json_body(request)
    req = RequestView(
        query=query_as_strings(request),
        body=body,
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_patch_fet_team, req)


@router.delete("/{reviewId}")
async def delete_fet_team(reviewId: str, request: Request):
    req = RequestView(
        query=query_as_strings(request),
        params={"reviewId": reviewId},
    )

    return await call_handler(handle_delete_fet_team, req)
