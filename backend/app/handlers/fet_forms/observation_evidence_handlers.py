from app.errors import HttpError
from app.handlers.fet_forms.observation_handlers import (
    open_observation_for_change,
    to_observation_dto,
)
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.docs.file_store import delete_file, save_file
from app.lib.docs.storage_location import OBSERVATIONS, folder_for_review
from app.lib.fet_forms.form_c import (
    EVIDENCE_CATEGORY,
    assert_can_attach_evidence,
    parse_criterion_index,
)
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.packet_lock import require_packet_open
from app.lib.fet_forms.review_form_access import (
    require_observation_writer,
    require_review,
)
from app.lib.request_ids import parse_positive_int
from app.repositories.fet_forms.course_observation_repository import find_by_id
from app.repositories.fet_forms.observation_evidence_repository import (
    delete_evidence,
    insert_evidence,
)

CHANGE_EVIDENCE = "change a course observation's evidence"


async def require_observation_evidence_upload(req):
    """Checks an evidence upload is allowed; runs before the file is read."""
    await open_observation_for_change(req, CHANGE_EVIDENCE)


async def handle_post_observation_evidence(req):
    existing, access = await open_observation_for_change(req, CHANGE_EVIDENCE)
    actor = access["actor"]
    review = await require_review(existing.get("review_id"))

    if not review.get("candidateId"):
        raise HttpError(400, "Review has no candidate")

    assert_can_attach_evidence(existing)

    body = req.body if isinstance(req.body, dict) else {}
    criterion_index = parse_criterion_index(body.get("criterionIndex"), existing.get("form_type"))
    upload = read_form_upload(req.file)

    file_path = await save_file(
        upload["file"].buffer,
        upload["file"].originalname,
        await folder_for_review(existing.get("review_id"), OBSERVATIONS),
    )
    await insert_evidence(
        observation_id=existing["id"],
        criterion_index=criterion_index,
        candidate_faculty_id=review["candidateId"],
        actor_id=actor["id"],
        category_label=EVIDENCE_CATEGORY,
        name=upload["name"],
        doc_type=upload["docType"],
        file_path=file_path,
    )

    def summarize(who):
        return action_summary(
            who,
            "added evidence to a course observation",
            candidate_clause(who, review),
        )

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "course_observation",
            "rowId": existing["id"],
            "summary": summarize,
        },
    )

    return {"status": 201, "json": to_observation_dto(await find_by_id(existing["id"]))}


async def handle_delete_observation_evidence(req):
    id_value = parse_positive_int(req.params.get("id"))
    evidence_id = parse_positive_int(req.params.get("evidenceId"))

    if not id_value or not evidence_id:
        raise HttpError(400, "Invalid evidence id")

    existing = await find_by_id(id_value)

    if not existing:
        raise HttpError(404, "Observation not found")

    await require_observation_writer(req, existing)
    await require_packet_open(existing.get("review_id"), CHANGE_EVIDENCE)
    review = await require_review(existing.get("review_id"))
    assert_can_attach_evidence(existing)

    for path in await delete_evidence(existing["id"], evidence_id):
        await delete_file(path)

    def summarize(who):
        return action_summary(
            who,
            "removed evidence from a course observation",
            candidate_clause(who, review),
        )

    await record_audit(
        req,
        {
            "action": "remove",
            "tableName": "course_observation",
            "rowId": existing["id"],
            "summary": summarize,
        },
    )

    return {"status": 200, "json": to_observation_dto(await find_by_id(existing["id"]))}
