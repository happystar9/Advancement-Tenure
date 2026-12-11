from fastapi import APIRouter, Request

from app.handlers.academic_terms.get_academic_terms import handle_get_academic_terms
from app.request_view import RequestView
from app.routes.common import call_handler, query_as_strings

router = APIRouter()


@router.get("")
async def get_academic_terms(request: Request):
    req = RequestView(query=query_as_strings(request), params={})

    return await call_handler(handle_get_academic_terms, req)
