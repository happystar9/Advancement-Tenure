from app.errors import HttpError
from app.lib.auth.acting import acting_from_request
from app.lib.auth.office_scope import OFFICE_ROLES
from app.lib.auth.roles import FET_ROLES
from app.lib.docs.review_access import require_review_access
from app.lib.dossiers.aa_review import is_aa_cleared
from app.lib.fet_forms.ended_access import ACCESS_ENDED_MESSAGE
from app.lib.fet_forms.packet_lock import require_packet_open
from app.repositories.fet_forms.review_form_repository import (
    find_assignment_roles,
    find_ended_assignment_role_names,
    find_review_form_context,
)
from app.repositories.people.faculty_repository import (
    find_faculty_by_id,
    with_acting_role,
)

FET_COMPREHENSIVE_TYPES = (
    "advancement",
    "tenure",
    "advancement_+_tenure",
    "interim",
    "advancement_+_interim",
)

AA_NOT_CLEARED_MESSAGE = "Academic Affairs has not approved this dossier"


def raise_unless_aa_cleared(review):
    if is_aa_cleared(review.get("reviewType"), review.get("aaStatus")):
        return

    raise HttpError(403, AA_NOT_CLEARED_MESSAGE)


def assignment_role_names(actor, roles):
    role_names = [row.get("roleName") for row in roles]
    acting = actor.get("roleName")

    if acting in OFFICE_ROLES and actor.get("officeName") == acting and acting not in role_names:
        role_names.append(acting)

    return role_names


def allows_comprehensive_write(review_type, role_names):
    if review_type in FET_COMPREHENSIVE_TYPES:
        return bool(FET_ROLES.intersection(role_names))

    return False


def allows_comprehensive_submit(review_type, role_names):
    if review_type in FET_COMPREHENSIVE_TYPES:
        return "fet_lead" in role_names

    return False


async def _require_comprehensive_role(req, review_id, allowed, message):
    access = await require_actor(req)
    actor = access["actor"]
    is_admin = access["isAdmin"]
    review = await require_review(review_id)

    if is_admin:
        return {"actor": actor, "isAdmin": is_admin, "review": review}

    roles = await find_assignment_roles(review_id, actor.get("id"))

    if not allowed(
        review.get("reviewType"),
        assignment_role_names(actor, roles),
    ):
        raise HttpError(403, message)

    raise_unless_aa_cleared(review)

    return {"actor": actor, "isAdmin": is_admin, "review": review}


async def require_comprehensive_writer(req, review_id):
    return await _require_comprehensive_role(
        req,
        review_id,
        allows_comprehensive_write,
        "You cannot edit this comprehensive review",
    )


async def require_comprehensive_submitter(req, review_id):
    return await _require_comprehensive_role(
        req,
        review_id,
        allows_comprehensive_submit,
        "You cannot submit this comprehensive review",
    )


async def raise_if_access_ended(review_id, faculty_id, role_names):
    """A 403 that says the actor's access has ended, when they still hold one of role_names on the review."""
    ended = await find_ended_assignment_role_names(review_id, faculty_id)

    if set(ended) & set(role_names):
        raise HttpError(403, ACCESS_ENDED_MESSAGE)


def fet_assignment_row(roles):
    return next((row for row in roles if row.get("roleName") in FET_ROLES), None)


async def require_fet_assignment(req, review_id, message=None):
    access = await require_actor(req)
    actor = access["actor"]
    is_admin = access["isAdmin"]
    review = await require_review(review_id)
    roles = await find_assignment_roles(review_id, actor.get("id"))
    fet_row = fet_assignment_row(roles)

    if fet_row is None:
        await raise_if_access_ended(review_id, actor.get("id"), FET_ROLES)
        raise HttpError(403, message or "You cannot record an observation for this review")

    if not is_admin:
        raise_unless_aa_cleared(review)

    return {
        "actor": actor,
        "isAdmin": is_admin,
        "review": review,
        "facReviewId": fet_row.get("id"),
    }


async def require_observation_writer(req, observation):
    access = await require_actor(req)
    actor = access["actor"]
    is_admin = access["isAdmin"]

    if is_admin:
        return {"actor": actor, "isAdmin": is_admin}

    if observation.get("observer_faculty_id") != actor.get("id"):
        raise HttpError(403, "You cannot edit this observation")

    roles = await find_assignment_roles(observation.get("review_id"), actor.get("id"))

    if fet_assignment_row(roles) is None:
        await raise_if_access_ended(observation.get("review_id"), actor.get("id"), FET_ROLES)
        raise HttpError(403, "You cannot edit this observation")

    raise_unless_aa_cleared(await require_review(observation.get("review_id")))

    return {"actor": actor, "isAdmin": is_admin}


def allows_recommendation_letter_write(role_names):
    return "fet_lead" in role_names


async def require_recommendation_letter_writer(req, review_id):
    access = await require_actor(req)
    actor = access["actor"]
    is_admin = access["isAdmin"]
    review = await require_review(review_id)

    if is_admin:
        return {"actor": actor, "isAdmin": is_admin, "review": review}

    roles = await find_assignment_roles(review_id, actor.get("id"))

    if not allows_recommendation_letter_write([row.get("roleName") for row in roles]):
        await raise_if_access_ended(review_id, actor.get("id"), {"fet_lead"})
        raise HttpError(403, "Only the FET lead can upload this letter")

    raise_unless_aa_cleared(review)

    return {"actor": actor, "isAdmin": is_admin, "review": review}


async def require_actor(req):
    acting = acting_from_request(req)
    role_name = acting["role_name"]
    is_admin = role_name == "admin"
    faculty_id = acting["faculty_id"]

    if not faculty_id:
        raise HttpError(400, "Faculty is required")

    actor = await find_faculty_by_id(faculty_id)

    if actor is None:
        raise HttpError(403, "Faculty not found")

    return {"actor": with_acting_role(actor, role_name), "isAdmin": is_admin}


async def require_review(review_id):
    review = await find_review_form_context(review_id)

    if review is None:
        raise HttpError(404, "Review not found")

    return review


# Reading a review's forms follows the same rule as reading the candidate's dossier.
async def require_review_reader(req, review_id):
    review = await require_review(review_id)

    await require_review_access(req, review.get("candidateId"), review_id)

    return review


async def require_additional_writer(req, review_id, message=None):
    access = await require_fet_assignment(
        req,
        review_id,
        message or "You cannot edit an additional comprehensive review",
    )

    await require_packet_open(review_id, "change an additional comprehensive review")

    return access
