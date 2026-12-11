from app.errors import HttpError
from app.lib.auth.acting import acting_from_request, require_staff_actor
from app.lib.js_values import to_iso_timestamp
from app.lib.request_ids import require_id
from app.repositories.fet_forms.review_synopsis_repository import find_letter_lock

SYNOPSIS_TEXT_LIMIT = 20000
READER_ROLES = ("atc", "admin", "provost", "president")
FORWARDED_READER_ROLES = ("provost", "president")
READER_DENIED = "Only A&T, admins, the Provost, and the President can view the A&T letter"
READER_WAITING = "The Provost and the President can view the A&T letter after the packet is sent"


async def require_atc(req):
    return await require_staff_actor(req, "atc", "Only A&T staff can manage the A&T letter")


async def require_reader(req):
    role_name = acting_from_request(req)["role_name"]

    if role_name not in READER_ROLES:
        raise HttpError(403, READER_DENIED)

    await require_staff_actor(req, role_name, READER_DENIED)

    if role_name not in FORWARDED_READER_ROLES:
        return role_name

    review_id = require_id(req.params.get("reviewId"), "review")
    lock = await find_letter_lock(review_id)

    if lock is None:
        raise HttpError(404, "Review not found")

    if not lock["isAtForward"]:
        raise HttpError(403, READER_WAITING)

    return role_name


# A&T can change its letter until an admin sends the packet to the Provost or ends the review early.
async def require_letter_open(review_id):
    lock = await find_letter_lock(review_id)

    if lock is None:
        raise HttpError(404, "Review not found")

    if lock["isAtForward"]:
        raise HttpError(409, "The packet was sent to the Provost, so the A&T letter can no longer be changed")

    if lock["isEndedEarly"]:
        raise HttpError(409, "The review was ended early, so the A&T letter can no longer be changed")


def text_verb(existing, text):
    if not text:
        return "cleared"
    return "edited" if existing else "wrote"


def synopsis_dto(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "uploadedAt": to_iso_timestamp(row["uploaded_at"]),
        "uploadedBy": row["uploaded_by"],
        "mime": row["mime"],
    }
