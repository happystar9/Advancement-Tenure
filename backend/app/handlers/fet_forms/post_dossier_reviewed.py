from app.db import with_transaction
from app.lib.fet_forms.dossier_review import (
    parse_prepare_step,
    to_dossier_review_payload,
)
from app.lib.fet_forms.review_form_access import require_fet_assignment
from app.lib.request_ids import require_id
from app.repositories.fet_forms.dossier_review_repository import (
    find_dossier_review_marks,
    save_prepare_step,
)


async def handle_post_dossier_reviewed(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(
        req,
        review_id,
        "You cannot record this preparation step",
    )
    fac_review_id = access["facReviewId"]
    body = req.body if isinstance(req.body, dict) else None
    step = parse_prepare_step(body.get("step") if body else None)

    async def write_mark(client):
        await save_prepare_step(
            client,
            fac_review_id=fac_review_id,
            step=step,
        )

    await with_transaction(write_mark)

    marks = await find_dossier_review_marks(review_id)

    return {"status": 200, "json": to_dossier_review_payload(marks)}
