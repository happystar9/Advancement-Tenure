from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.request_ids import require_id
from app.repositories.people.faculty_repository import find_faculty_by_id


async def require_own_faculty(req):
    faculty_id = require_id(req.params.get("facultyId"), "faculty")
    acting = acting_from_request(req)
    if acting["role_name"] != "faculty_member" or acting["faculty_id"] != faculty_id:
        raise HttpError(403, "Faculty can only manage their own advancement preference")
    if not await find_faculty_by_id(faculty_id):
        raise HttpError(404, "Faculty not found")
    return faculty_id
