import asyncio

from fastapi.responses import Response

from app.errors import HttpError
from app.lib.auth.acting import require_admin_session
from app.lib.auth.roles import is_staff_role
from app.lib.docs.review_access import require_review_access
from app.lib.file_response_headers import file_response_headers
from app.lib.request_ids import require_id
from app.lib.people.id_photo import fetch_id_photo, is_valid_badger_id
from app.lib.people.tenure_clock_summary import tenure_clock_summary
from app.lib.people.scheduled_dossier_due import scheduled_dossier_due
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.people.faculty_repository import (
    find_faculty_by_id,
    find_faculty_by_role_name,
)
from app.repositories.people.staff_repository import find_staff_by_role_name


async def handle_get_people(req):
    require_admin_session(req)
    role_name = req.query.get("role") if isinstance(req.query.get("role"), str) else ""

    if not role_name:
        return {"status": 200, "json": {"people": []}}

    people = (
        await find_staff_by_role_name(role_name)
        if await is_staff_role(role_name)
        else await find_faculty_by_role_name(role_name)
    )

    return {"status": 200, "json": {"people": people}}


async def handle_get_faculty_person(req):
    faculty_id = require_id(req.params.get("facultyId"), "faculty")
    await require_review_access(req, faculty_id)

    person = await find_faculty_by_id(faculty_id)

    if person is None:
        raise HttpError(404, "Faculty not found")

    semesters = await load_academic_semesters()

    return {
        "status": 200,
        "json": {
            "person": {
                **person,
                "scheduledDossierDue": scheduled_dossier_due(person, semesters),
                "tenureClock": tenure_clock_summary(person, semesters),
            },
        },
    }


ID_PHOTO_CACHE_CONTROL = "private, max-age=86400"


async def handle_get_id_photo(badger_id):
    if not is_valid_badger_id(badger_id):
        raise HttpError(404, "Photo not found")

    photo = await asyncio.to_thread(fetch_id_photo, badger_id)

    if photo is None:
        raise HttpError(404, "Photo not found")

    body, content_type = photo

    return Response(
        content=body,
        media_type=content_type,
        headers=file_response_headers({"Cache-Control": ID_PHOTO_CACHE_CONTROL}),
    )
