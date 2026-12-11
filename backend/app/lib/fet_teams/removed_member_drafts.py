import logging

from app.lib.docs.file_store import delete_file
from app.repositories.fet_forms.comprehensive_review_repository import (
    delete_own_additional_review,
    has_draft_additional_review,
)
from app.repositories.fet_forms.course_observation_repository import (
    delete_draft,
    find_draft_ids_for_member,
)
from app.repositories.fet_forms.observation_evidence_repository import delete_all_evidence

logger = logging.getLogger("app")


async def _delete_draft_observations(review_id, faculty_id):
    for observation_id in await find_draft_ids_for_member(review_id, faculty_id):
        unused_paths = await delete_all_evidence(observation_id)
        removed = await delete_draft(observation_id)

        for path in unused_paths + removed["unusedPaths"]:
            await delete_file(path)


async def _delete_draft_additional_review(review_id, faculty_id):
    if not await has_draft_additional_review(review_id, faculty_id):
        return

    removed = await delete_own_additional_review(review_id, faculty_id)

    for path in (removed or {}).get("unusedPaths") or []:
        await delete_file(path)


# Submitted work from a removed member stays with the review; their unsubmitted drafts go.
async def delete_removed_member_drafts(review_id, faculty_ids):
    for faculty_id in dict.fromkeys(faculty_ids):
        try:
            await _delete_draft_observations(review_id, faculty_id)
            await _delete_draft_additional_review(review_id, faculty_id)
        except Exception:
            logger.exception("Drafts for removed FET member %s on review %s were not deleted", faculty_id, review_id)
