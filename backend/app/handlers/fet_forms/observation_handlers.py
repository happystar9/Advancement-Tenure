from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, candidate_clause
from app.lib.audit.record_audit import record_audit
from app.lib.docs.file_store import delete_file
from app.lib.docs.storage_location import OBSERVATIONS, folder_for_review
from app.lib.auth.acting import acting_from_request
from app.lib.fet_forms.viewer_filter import review_viewer, submitted_observations
from app.lib.fet_forms.form_c import (
    empty_form_c_payload,
    form_c_submit_error,
    observation_list_fields,
    parse_form_c_payload,
    parse_form_type,
    parse_required_form_type,
)
from app.lib.fet_forms.form_pdf import refresh_quietly
from app.lib.fet_forms.form_pdf_refresh import refresh_observation_pdf
from app.lib.docs.upload_files import read_form_upload
from app.lib.fet_forms.form_work_product import (
    apply_draft_write,
    assert_is_draft,
    to_work_product_dto,
)
from app.lib.fet_forms.form_uploads import (
    delete_unused_paths,
    require_candidate,
    store_form_upload,
)
from app.lib.fet_forms.packet_lock import require_packet_open
from app.lib.fet_forms.review_form_access import (
    require_fet_assignment,
    require_observation_writer,
    require_review,
    require_review_reader,
)
from app.lib.fet_forms.review_form_permissions import review_form_permissions
from app.lib.request_ids import require_id
from app.lib.js_values import to_iso_date
from app.repositories.fet_forms.course_observation_repository import (
    delete_draft,
    find_by_id,
    find_by_review_id,
    insert_draft,
    submit_row,
    update_draft,
)
from app.repositories.fet_forms.observation_evidence_repository import (
    delete_all_evidence,
)

CHANGE_OBSERVATION = "change a course observation"


def to_observation_dto(row):
    return to_work_product_dto(
        row,
        {
            "observerFacultyId": row.get("observer_faculty_id"),
            "observerName": row.get("observer_name") or None,
            "isObserverRemoved": bool(row.get("is_observer_removed")),
            "formType": row.get("form_type") or "c1",
            "courseObserved": row.get("course_observed"),
            "observedOn": to_iso_date(row.get("observed_on")),
            "evidence": row.get("evidence") or [],
        },
    )


async def handle_get_review_observations(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    review = await require_review_reader(req, review_id)
    rows = await find_by_review_id(review_id)

    if review_viewer(acting_from_request(req), review.get("candidateId")):
        rows = submitted_observations(rows)

    permissions = await review_form_permissions(req, review_id)

    return {
        "status": 200,
        "json": {"observations": [to_observation_dto(row) for row in rows], **permissions},
    }


async def handle_post_review_observation(req):
    review_id = require_id(req.params.get("reviewId"), "review")

    access = await require_fet_assignment(req, review_id)
    await require_packet_open(review_id, "add a course observation")
    actor = access["actor"]
    fac_review_id = access["facReviewId"]
    body = req.body if isinstance(req.body, dict) else {}
    form_type = parse_form_type(body.get("formType"))

    if form_type is None:
        raise HttpError(400, "Form type is not valid")

    payload = empty_form_c_payload({"formType": form_type})
    row = await insert_draft(
        fac_review_id=fac_review_id,
        source="form",
        payload=payload,
        doc_id=None,
        course_observed=None,
        observed_on=None,
        actor_id=actor["id"],
        form_type=form_type,
    )

    if row is None:
        raise HttpError(404, "Course observation not found")

    def summarize(who):
        return action_summary(
            who,
            "started a course observation",
            candidate_clause(who, access.get("review")),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "course_observation",
            "rowId": row["id"],
            "summary": summarize,
        },
    )

    return {"status": 201, "json": to_observation_dto(row)}


async def handle_patch_observation(req):
    id_value = require_id(req.params.get("id"), "observation")

    existing = await find_by_id(id_value)

    if not existing:
        raise HttpError(404, "Observation not found")

    access = await require_observation_writer(req, existing)
    await require_packet_open(existing.get("review_id"), CHANGE_OBSERVATION)
    actor = access["actor"]
    payload = parse_form_c_payload(req.body)

    next_write = apply_draft_write(existing, {"source": "form", "payload": payload})
    fields = observation_list_fields(next_write["payload"])
    saved = await update_draft(
        id=existing["id"],
        source=next_write["source"],
        payload=next_write["payload"],
        doc_id=next_write["docId"],
        course_observed=fields["courseObserved"],
        observed_on=fields["observedOn"],
        actor_id=actor["id"],
        form_type=next_write["payload"].get("formType") or "c1",
    )
    await delete_unused_paths(saved)

    return {"status": 200, "json": to_observation_dto(saved["row"])}


async def handle_delete_observation(req):
    id_value = require_id(req.params.get("id"), "observation")

    existing = await find_by_id(id_value)

    if not existing:
        raise HttpError(404, "Observation not found")

    await require_observation_writer(req, existing)
    await require_packet_open(existing.get("review_id"), "remove a course observation")
    assert_is_draft(existing)
    review = await require_review(existing.get("review_id"))
    unused_paths = await delete_all_evidence(existing["id"])
    removed = await delete_draft(existing["id"])

    for path in unused_paths:
        await delete_file(path)

    await delete_unused_paths(removed)

    def summarize(who):
        return action_summary(
            who,
            "removed a course observation",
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

    return {"status": 204}


FORM_C_CATEGORY = "Course observations from fellow faculty"


async def open_observation_for_change(req, action):
    """Returns the observation and the writer's access, or raises if they may not change it."""
    id_value = require_id(req.params.get("id"), "observation")

    existing = await find_by_id(id_value)

    if not existing:
        raise HttpError(404, "Observation not found")

    access = await require_observation_writer(req, existing)
    await require_packet_open(existing.get("review_id"), action)

    return existing, access


async def require_observation_file_upload(req):
    """Checks an observation file upload is allowed; runs before the file is read."""
    await open_observation_for_change(req, CHANGE_OBSERVATION)


async def handle_post_observation_file(req):
    existing, access = await open_observation_for_change(req, CHANGE_OBSERVATION)
    actor = access["actor"]
    review = await require_review(existing.get("review_id"))

    require_candidate(review)

    body = req.body if isinstance(req.body, dict) else {}
    form_type = parse_required_form_type(body.get("formType"))

    if not form_type:
        raise HttpError(400, "Form type is required")

    upload = read_form_upload(req.file)

    apply_draft_write(existing, {"source": "file", "docId": 0})

    _, doc_id = await store_form_upload(
        upload,
        await folder_for_review(existing.get("review_id"), OBSERVATIONS),
        review,
        actor["id"],
        FORM_C_CATEGORY,
    )

    saved = await update_draft(
        id=existing["id"],
        source="file",
        payload=None,
        doc_id=doc_id,
        course_observed=None,
        observed_on=None,
        actor_id=actor["id"],
        form_type=form_type,
    )
    await delete_unused_paths(saved)
    row = saved["row"]

    if row is None:
        raise HttpError(404, "Course observation not found")

    def summarize(who):
        return action_summary(
            who,
            "uploaded a course observation file",
            candidate_clause(who, review),
        )

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "course_observation",
            "rowId": row["id"],
            "summary": summarize,
        },
    )

    return {"status": 200, "json": to_observation_dto(row)}


async def handle_post_observation_submit(req):
    id_value = require_id(req.params.get("id"), "observation")

    existing = await find_by_id(id_value)

    if not existing:
        raise HttpError(404, "Observation not found")

    access = await require_observation_writer(req, existing)
    await require_packet_open(existing.get("review_id"), CHANGE_OBSERVATION)
    actor = access["actor"]
    review = await require_review(existing.get("review_id"))

    assert_is_draft(existing)

    if existing.get("source") == "form":
        error = form_c_submit_error(existing.get("payload"))

        if error:
            raise HttpError(400, error)

    row = await submit_row(existing, actor["id"])
    await refresh_quietly(refresh_observation_pdf, row["id"])

    def summarize(who):
        return action_summary(
            who,
            "submitted a course observation",
            candidate_clause(who, review),
        )

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "course_observation",
            "rowId": row["id"],
            "summary": summarize,
        },
    )

    return {"status": 200, "json": to_observation_dto(row)}
