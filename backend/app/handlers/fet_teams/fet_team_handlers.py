from app.errors import HttpError
from app.lib.audit.audit_summary import action_summary, for_person_clause, join_clauses
from app.lib.audit.record_audit import record_audit
from app.lib.audit.request_actor import to_person_name
from app.lib.auth.acting import acting_from_request, require_admin_session
from app.lib.fet_teams.team_visibility import (
    is_acting_dean,
    teams_for_viewer,
    teams_on_roster,
    without_end_reason,
)
from app.lib.fet_teams.validate_fet_team import (
    CREATE_MIN_MEMBERS,
    EDIT_MIN_MEMBERS,
    actor_ids,
    read_assignment,
    require_candidate,
    require_members,
    require_team_editor,
    validate_fet_assignment,
)
from app.lib.js_values import js_integer
from app.lib.request_ids import require_id
from app.lib.people.names import full_name
from app.lib.fet_teams.team_review_choice import patch_review_type, resolve_create_review_id
from app.repositories.fet_teams.fet_review_repository import (
    find_fet_team_by_review_id,
    find_fet_teams,
)
from app.repositories.dossiers.dossier_lookup import ensure_current_dossier
from app.repositories.fet_teams.fet_review_write import delete_fet_team, save_fet_team
from app.repositories.people.faculty_repository import find_faculty_by_id
from app.lib.email.review_notifications import notify_team_saved


MINE_SCOPE = "mine"
ALL_SCOPE = "all"


# A dean sees their whole division; everyone else is narrowed from the full list.
async def visible_fet_teams(viewer, role_name):
    if is_acting_dean(viewer, role_name):
        return await find_fet_teams(viewer.get("division"))

    return teams_for_viewer(await find_fet_teams(None), viewer, role_name)


async def handle_get_fet_teams(req):
    acting = acting_from_request(req)
    faculty_id = acting["faculty_id"]
    role_name = acting["role_name"]

    # The masquerade picker counts every person's teams, even while the admin is acting as someone else.
    if req.query.get("scope") == ALL_SCOPE:
        require_admin_session(req)

        return {"status": 200, "json": {"teams": await find_fet_teams(None)}}

    if not faculty_id and role_name == "admin":
        teams = await find_fet_teams(None)
        viewer_name = "Academic Affairs Admin"

        return {
            "status": 200,
            "json": {
                "teams": teams,
                "viewer": {
                    "id": None,
                    "name": viewer_name,
                    "division": None,
                },
            },
        }

    viewer = await find_faculty_by_id(faculty_id)

    if not viewer:
        raise HttpError(400, "A faculty viewer is required")

    if req.query.get("scope") == MINE_SCOPE:
        teams = teams_on_roster(await find_fet_teams(None, member_id=faculty_id), faculty_id)
    else:
        teams = await visible_fet_teams(viewer, role_name)

    teams = [without_end_reason(team) for team in teams]

    return {
        "status": 200,
        "json": {
            "teams": teams,
            "viewer": {
                "id": viewer.get("id"),
                "name": full_name(viewer.get("firstName"), viewer.get("lastName")),
                "division": viewer.get("division"),
            },
        },
    }


async def handle_post_fet_team(req):
    body = req.body if isinstance(req.body, dict) else None
    acting = acting_from_request(req)
    actor = await require_team_editor(
        acting["faculty_id"],
        acting["staff_id"],
        acting["role_name"],
    )
    ids = actor_ids(actor)
    assignment = read_assignment(body)

    if not assignment.get("facultyId"):
        raise HttpError(400, "Faculty is required")

    allowed_review_types = {
        "advancement",
        "tenure",
        "advancement_+_tenure",
        "interim",
        "advancement_+_interim",
    }

    if assignment.get("reviewType") not in allowed_review_types:
        raise HttpError(400, "Review type must be advancement, tenure, "
                    "advancement + tenure, interim, or advancement + interim")

    candidate = await require_candidate(assignment["facultyId"], actor)
    members_result = await require_members(assignment["memberIds"], assignment["leadId"])
    lead = members_result["lead"]
    members = members_result["members"]
    error = validate_fet_assignment(
        candidate_id=candidate["id"],
        candidate_division=candidate.get("division"),
        lead=lead,
        members=members,
        due_date=assignment.get("dueDate"),
        min_members=CREATE_MIN_MEMBERS,
    )

    if error:
        raise HttpError(400, error)

    # A dossier from an ended or finished review moves to the past, so the new review gets a fresh one.
    await ensure_current_dossier(candidate["id"])
    review_id = await resolve_create_review_id(assignment, candidate["id"])
    saved_id = await save_fet_team(
        review_id=review_id,
        faculty_id=candidate["id"],
        review_type=assignment["reviewType"],
        due_date=assignment["dueDate"],
        lead_id=assignment["leadId"],
        member_ids=assignment["memberIds"],
        faculty_actor_id=ids["facultyId"],
        staff_actor_id=ids["staffId"],
        is_create=True,
    )

    team = await find_fet_team_by_review_id(
        saved_id,
        None if actor.get("isGlobal") else actor.get("division"),
    )

    division = (candidate.get("division") or "").strip()

    def summarize(who):
        return action_summary(
            who,
            "created a Faculty Evaluation Team",
            join_clauses(
                for_person_clause(who, candidate["id"], to_person_name(candidate)),
                f"in {division}" if division else None,
            ),
        )

    await record_audit(
        req,
        {
            "action": "add",
            "tableName": "review",
            "rowId": saved_id,
            "summary": summarize,
        },
    )
    await notify_team_saved(saved_id)

    return {"status": 201, "json": {"team": team}}


async def handle_patch_fet_team(req):
    body = req.body if isinstance(req.body, dict) else None
    acting = acting_from_request(req)
    actor = await require_team_editor(
        acting["faculty_id"],
        acting["staff_id"],
        acting["role_name"],
    )
    ids = actor_ids(actor)
    review_id = require_id(req.params.get("reviewId"), "review")
    assignment = read_assignment(body)

    existing = await find_fet_team_by_review_id(
        review_id,
        None if actor.get("isGlobal") else actor.get("division"),
    )

    if not existing:
        raise HttpError(404, "Faculty Evaluation Team not found")

    if existing.get("isFetForward"):
        raise HttpError(409, "This team has sent its packet to A&T and can no longer be edited")

    if existing.get("endedEarlyAt"):
        raise HttpError(409, "This review was ended early and can no longer be edited")

    faculty_id = (
        assignment.get("facultyId")
        if assignment.get("facultyId") is not None
        else js_integer(existing.get("facultyId"))
    )
    candidate = await require_candidate(faculty_id, actor)
    members_result = await require_members(assignment["memberIds"], assignment["leadId"])
    lead = members_result["lead"]
    members = members_result["members"]
    error = validate_fet_assignment(
        candidate_id=candidate["id"],
        candidate_division=candidate.get("division"),
        lead=lead,
        members=members,
        due_date=assignment.get("dueDate"),
        min_members=EDIT_MIN_MEMBERS,
    )

    if error:
        raise HttpError(400, error)

    review_type = patch_review_type(body, actor, existing)

    await save_fet_team(
        review_id=review_id,
        faculty_id=candidate["id"],
        review_type=review_type,
        due_date=assignment["dueDate"],
        lead_id=assignment["leadId"],
        member_ids=assignment["memberIds"],
        faculty_actor_id=ids["facultyId"],
        staff_actor_id=ids["staffId"],
        is_create=False,
        is_type_change=review_type != existing.get("reviewType"),
    )

    team = await find_fet_team_by_review_id(
        review_id,
        None if actor.get("isGlobal") else actor.get("division"),
    )

    division = (candidate.get("division") or "").strip()

    def summarize(who):
        return action_summary(
            who,
            "updated a Faculty Evaluation Team",
            join_clauses(
                for_person_clause(who, candidate["id"], to_person_name(candidate)),
                f"in {division}" if division else None,
            ),
        )

    await record_audit(
        req,
        {
            "action": "edit",
            "tableName": "review",
            "rowId": review_id,
            "summary": summarize,
        },
    )
    await notify_team_saved(review_id)

    return {"status": 200, "json": {"team": team}}


async def handle_delete_fet_team(req):
    acting = acting_from_request(req)
    actor = await require_team_editor(
        acting["faculty_id"],
        acting["staff_id"],
        acting["role_name"],
    )
    review_id = require_id(req.params.get("reviewId"), "review")

    existing = await find_fet_team_by_review_id(
        review_id,
        None if actor.get("isGlobal") else actor.get("division"),
    )

    if not existing:
        raise HttpError(404, "Faculty Evaluation Team not found")

    if existing.get("hasLetter") or existing.get("isFetForward"):
        raise HttpError(409, "This team has already written its letter and cannot be deleted")

    await delete_fet_team(review_id)

    division = (existing.get("division") or "").strip()

    def summarize(who):
        return action_summary(
            who,
            "deleted a Faculty Evaluation Team",
            join_clauses(
                for_person_clause(who, existing.get("facultyId"), existing.get("faculty")),
                f"in {division}" if division else None,
            ),
        )

    await record_audit(
        req,
        {
            "action": "remove",
            "tableName": "review",
            "rowId": review_id,
            "summary": summarize,
        },
    )

    return {"status": 200, "json": {"reviewId": review_id}}
