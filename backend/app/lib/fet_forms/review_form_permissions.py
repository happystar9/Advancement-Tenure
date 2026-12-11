"""What the signed-in person may do on a review's forms, for the pages to show or hide controls.
Each flag uses the same rule as the handler that allows or refuses the write.
"""

from app.errors import HttpError
from app.lib.dossiers.aa_review import is_aa_cleared
from app.lib.fet_forms.packet_lock import is_packet_closed
from app.lib.fet_forms.review_form_access import (
    FET_COMPREHENSIVE_TYPES,
    allows_comprehensive_submit,
    allows_comprehensive_write,
    allows_recommendation_letter_write,
    assignment_role_names,
    fet_assignment_row,
    require_actor,
)
from app.repositories.fet_forms.review_form_repository import (
    find_assignment_roles,
    find_review_form_context,
)

DENIED = {
    "canWriteComprehensive": False,
    "canSubmitComprehensive": False,
    "canWriteAdditionalComprehensive": False,
    "canWriteObservation": False,
    "canWriteLetter": False,
}


def form_permissions(review_type, is_admin, actor, roles, is_closed, is_cleared=True):
    role_names = assignment_role_names(actor, roles)
    has_fet_assignment = fet_assignment_row(roles) is not None
    may_write = is_admin or is_cleared

    return {
        "canWriteComprehensive": may_write and (
            is_admin or allows_comprehensive_write(review_type, role_names)
        ),
        "canSubmitComprehensive": may_write and (
            is_admin or allows_comprehensive_submit(review_type, role_names)
        ),
        "canWriteAdditionalComprehensive": may_write and has_fet_assignment and not is_closed,
        "canWriteObservation": may_write and has_fet_assignment and not is_closed,
        "canWriteLetter": may_write and (
            is_admin or allows_recommendation_letter_write(
                [row.get("roleName") for row in roles],
            )
        ),
    }


async def review_form_permissions(req, review_id):
    review = await find_review_form_context(review_id)
    review_type = (review or {}).get("reviewType")
    kind = {"isFetComprehensive": review_type in FET_COMPREHENSIVE_TYPES}

    if review is None:
        return {**DENIED, **kind}

    try:
        access = await require_actor(req)
    except HttpError:
        return {**DENIED, **kind}

    actor = access["actor"]
    roles = await find_assignment_roles(review_id, actor.get("id"))
    is_closed = await is_packet_closed(review_id)
    is_cleared = is_aa_cleared(review_type, review.get("aaStatus"))

    return {
        **form_permissions(review_type, access["isAdmin"], actor, roles, is_closed, is_cleared),
        **kind,
    }
