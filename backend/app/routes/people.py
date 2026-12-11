from fastapi import APIRouter, Request

from app.handlers.people.people_handlers import (
    handle_get_faculty_person,
    handle_get_id_photo,
    handle_get_people,
)
from app.lib.auth.acting import require_admin_session
from app.repositories.people.person_admin import find_admin_people
from app.request_view import RequestView
from app.routes.common import (
    call_handler,
    json_ok_response,
    query_as_strings,
)

router = APIRouter()


@router.get("")
async def get_people(request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(query=query_as_strings(request), params={}, identity=identity)

    return await call_handler(handle_get_people, req)


@router.get("/admin")
async def get_admin_people(request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(query=query_as_strings(request), params={}, identity=identity)
    require_admin_session(req)
    people = await find_admin_people()

    return json_ok_response(200, {"people": people})


@router.get("/faculty/{facultyId}")
async def get_faculty_person(facultyId: str, request: Request):
    identity = getattr(request.state, "identity", None)
    req = RequestView(
        query=query_as_strings(request),
        params={"facultyId": facultyId},
        identity=identity,
    )

    return await call_handler(handle_get_faculty_person, req)


@router.get("/photos/{badgerId}")
async def get_id_photo(badgerId: str):
    return await handle_get_id_photo(badgerId)
