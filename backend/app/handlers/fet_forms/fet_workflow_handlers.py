import asyncio

from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.fet_forms.fet_workflow import fet_workflow
from app.lib.fet_forms.form_d import to_acknowledgment_dto
from app.lib.fet_forms.recommendation_letter import to_agreement_dto
from app.lib.fet_forms.review_form_access import require_review_reader
from app.lib.request_ids import require_id, parse_positive_int
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_by_review_id as find_comprehensive_by_review_id,
)
from app.repositories.fet_forms.course_observation_repository import (
    find_by_review_id as find_observations_by_review_id,
)
from app.repositories.fet_forms.form_d_acknowledgment_repository import find_form_d_acknowledgments
from app.repositories.fet_forms.recommendation_letter_repository import find_letter_agreements
from app.repositories.fet_teams.fet_review_repository import find_fet_team_by_review_id


async def load_fet_workflow(review_id, faculty_id):
    team = await find_fet_team_by_review_id(review_id, None)

    if team is None:
        raise HttpError(404, "FET team not found")

    observations, comprehensive, acknowledgments, agreements = await asyncio.gather(
        find_observations_by_review_id(review_id),
        find_comprehensive_by_review_id(review_id),
        find_form_d_acknowledgments(review_id),
        find_letter_agreements(review_id),
    )

    return fet_workflow(
        viewer_id=faculty_id,
        team=team,
        observations=observations,
        comprehensive_status=(comprehensive or {}).get("status"),
        acknowledgments=[to_acknowledgment_dto(row) for row in acknowledgments],
        agreements=[to_agreement_dto(row) for row in agreements],
    )


async def handle_get_fet_workflow(req):
    """One member's place in the FET steps: the viewer by default, or ?facultyId= (a lead, for progress views)."""
    review_id = require_id(req.params.get("reviewId"), "review")

    await require_review_reader(req, review_id)
    requested = req.query.get("facultyId")
    faculty_id = parse_positive_int(requested) if requested else acting_from_request(req)["faculty_id"]

    return {"status": 200, "json": await load_fet_workflow(review_id, faculty_id)}
