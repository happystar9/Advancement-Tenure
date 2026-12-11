from app.errors import HttpError
from app.lib.docs.viewer_docs import docs_for_viewer, visible_doc_id
from app.lib.docs.review_access import require_review_access
from app.lib.dossiers.copy_preview import copy_categories
from app.lib.dossiers.dossier_categories import group_dossier_categories
from app.lib.dossiers.fet_review_window import PAST_DOSSIER_MESSAGE, is_acting_as_fet
from app.lib.request_ids import require_id, parse_positive_int
from app.repositories.dossiers.dossier_contents import (
    find_dossier_categories,
    find_dossier_docs,
    find_dossier_folders,
)
from app.repositories.dossiers.dossier_lookup import find_faculty_by_id
from app.repositories.dossiers.past_dossier_repository import (
    find_past_dossier,
    find_past_dossiers,
)
from app.repositories.fet_forms.letter_dissent_repository import find_dissent_letters
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_by_review_id,
)


async def handle_get_past_dossier(req):
    faculty_id = parse_positive_int(req.params.get("facultyId"))
    dossier_id = parse_positive_int(req.params.get("dossierId"))

    if not faculty_id or not dossier_id:
        raise HttpError(400, "Invalid faculty or dossier id")

    await require_review_access(req, faculty_id)

    if is_acting_as_fet(req):
        raise HttpError(403, PAST_DOSSIER_MESSAGE)

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    past = await find_past_dossier(faculty_id, dossier_id)

    if not past:
        raise HttpError(404, "Past dossier not found")

    docs = await docs_for_viewer(req, faculty_id, await find_dossier_docs(dossier_id))
    folders = await find_dossier_folders(dossier_id)
    category_rows = await find_dossier_categories()
    faculty_name = (
        f"{faculty['firstName']} {faculty['lastName']}"
        if faculty.get("firstName") and faculty.get("lastName")
        else None
    )

    review_id = past["reviewId"]
    letter = await find_by_review_id(review_id) if review_id else None
    dissent_rows = await find_dissent_letters(review_id) if review_id else []
    letter_doc_id = await visible_doc_id(req, faculty_id, letter.get("doc_id") if letter else None)
    dissent_doc_id = await visible_doc_id(req, faculty_id, dissent_rows[0].get("doc_id") if dissent_rows else None)

    return {
        "status": 200,
        "json": {
            "facultyId": faculty_id,
            "facultyName": faculty_name,
            "dossierId": past["dossierId"],
            "submittedAt": past["submittedAt"],
            "academicYear": past["academicYear"],
            "reviewType": past["reviewType"],
            "reviewId": past["reviewId"],
            "hasLetter": past["hasLetter"],
            "hasDissent": past["hasDissent"],
            "letterDocId": letter_doc_id,
            "dissentDocId": dissent_doc_id,
            "outcomes": past["outcomes"],
            "finalDecision": past["finalDecision"],
            "categories": group_dossier_categories(category_rows, docs, folders),
            "copyCategories": copy_categories(),
        },
    }


async def handle_get_past_dossiers(req):
    faculty_id = require_id(req.params.get("facultyId"), "faculty")

    await require_review_access(req, faculty_id)

    if is_acting_as_fet(req):
        raise HttpError(403, PAST_DOSSIER_MESSAGE)

    faculty = await find_faculty_by_id(faculty_id)

    if not faculty:
        raise HttpError(404, "Faculty not found")

    past = await find_past_dossiers(faculty_id)

    return {
        "status": 200,
        "json": {
            "facultyId": faculty_id,
            "pastDossiers": past,
        },
    }
