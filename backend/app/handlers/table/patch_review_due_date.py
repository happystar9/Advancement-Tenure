from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, possessive
from app.lib.audit.record_audit import record_audit
from app.lib.auth.acting import acting_from_request
from app.lib.dossiers.aa_review import parse_extension
from app.lib.fet_forms.step_due_extensions import STEP_DUE_EXTENSIONS
from app.lib.request_ids import require_id
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.table.review_repository import set_step_due_extension


def due_date_summary(actor, review, step, extension):
    target = f"{possessive(review.get('candidateName'))} {step['label']} due date"

    if extension:
        return action_summary(actor, "extended", f"{target} to {extension.isoformat()}")

    return action_summary(actor, "removed the extension on", target)


async def handle_patch_review_due_date(req):
    if acting_from_request(req)["role_name"] != "admin":
        raise HttpError(403, "Only Academic Affairs can change FET due dates")

    review_id = require_id(req.params.get("reviewId"), "review")

    body = req.body if isinstance(req.body, dict) else {}
    step_id = str(body.get("step") or "")
    step = STEP_DUE_EXTENSIONS.get(step_id)

    if not step:
        raise HttpError(400, "Choose a FET step to change")

    extension, error = parse_extension(body.get("dueExtendedTo"))

    if error:
        raise HttpError(400, error)

    review = await find_review_form_context(review_id)

    if not review or not await set_step_due_extension(review_id, step["column"], extension):
        raise HttpError(404, "Review not found")

    due_extended_to = extension.isoformat() if extension else None

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "review",
            "rowId": review_id,
            "summary": lambda actor: due_date_summary(actor, review, step, extension),
            "details": {"step": step_id, "dueExtendedTo": due_extended_to},
        },
    )

    return {
        "status": 200,
        "json": {"reviewId": review_id, "step": step_id, "dueExtendedTo": due_extended_to},
    }
