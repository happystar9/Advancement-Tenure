"""The FET review type a dossier is submitted for. Submitting does not start a review;
the review starts when an admin makes the FET, which attaches to the submitted dossier.
"""

from app.lib.review_types import FET_REVIEW_TYPES
from app.lib.people.tenure_status import is_reviewed_faculty
from app.lib.table.due_fet_rows import due_review_type
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.people.faculty_repository import faculty_eligibility, find_faculty_for_eligibility


def is_fet_review(review):
    return bool(review) and review.get("type") in FET_REVIEW_TYPES


async def due_fet_review_type(faculty_id):
    person = await find_faculty_for_eligibility(faculty_id)

    if not person or not is_reviewed_faculty(person):
        return None

    semesters = await load_academic_semesters()

    return due_review_type(faculty_eligibility(person, semesters), person.get("wantsAdvancement"))


async def submit_review_type(faculty_id, current):
    if is_fet_review(current):
        return current["type"]

    return await due_fet_review_type(faculty_id)
