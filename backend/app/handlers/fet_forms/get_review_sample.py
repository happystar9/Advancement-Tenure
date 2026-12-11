from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.fet_forms.review_form_access import require_fet_assignment, require_review
from app.lib.request_ids import require_id
from app.lib.samples.shared_samples import (
    find_shared_sample,
    is_review_sample,
    record_sample_view,
    sample_web_url,
)


# Admins view a team's progress without a seat on it, so they may open its blank samples too.
async def _sample_review(req, review_id):
    if acting_from_request(req)["is_admin"]:
        return await require_review(review_id)

    access = await require_fet_assignment(req, review_id, "You cannot open samples for this review")

    return access["review"]


async def handle_get_review_sample(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    sample = find_shared_sample(req.params.get("sampleId"))

    if not is_review_sample(sample):
        raise HttpError(404, "Sample not found")

    review = await _sample_review(req, review_id)
    url = await sample_web_url(sample)

    await record_sample_view(req, sample, review, review_id)

    return {"status": 302, "url": url}
