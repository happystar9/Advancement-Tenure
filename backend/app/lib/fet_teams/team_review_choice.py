from app.errors import HttpError
from app.lib.fet_teams.validate_fet_team import parse_review_type
from app.lib.js_values import js_integer
from app.repositories.fet_teams.fet_review_repository import find_open_fet_review


# A new team joins the faculty member's open review, or starts a fresh one when none is open.
# A body reviewId is only trusted when it is that open review.
async def resolve_create_review_id(assignment, faculty_id):
    open_review = await find_open_fet_review(faculty_id)
    requested_id = assignment.get("reviewId")

    if requested_id and (not open_review or js_integer(open_review.get("id")) != requested_id):
        raise HttpError(409, "That review is not open for this faculty member. Start a new review instead")

    require_team_can_join(open_review)

    return open_review.get("id") if open_review else None


# A review that already has a team, or has been sent past the team stage, cannot take a new team.
def require_team_can_join(open_review):
    if not open_review:
        return

    if open_review.get("hasFet"):
        raise HttpError(409, "That faculty member already has a Faculty Evaluation Team")

    if open_review.get("isForwarded"):
        raise HttpError(409, "That review has already been sent forward")


# Only an admin can change the review type of an existing team; a dean's edit keeps it.
def patch_review_type(body, actor, existing):
    has_requested_type = isinstance(body, dict) and body.get("reviewType") is not None

    if not actor.get("isStaff") or not has_requested_type:
        return existing.get("reviewType")

    review_type = parse_review_type(body.get("reviewType"))

    if review_type is None:
        raise HttpError(400, "Review type must be advancement, tenure, "
                    "advancement + tenure, interim, or advancement + interim")

    return review_type
