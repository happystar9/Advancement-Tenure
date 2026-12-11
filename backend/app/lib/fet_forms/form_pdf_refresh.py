from app.lib.docs.storage_location import (
    COMPREHENSIVE,
    OBSERVATIONS,
    SYNOPSIS,
    folder_for_review,
    review_folder_name,
)
from app.lib.fet_forms.form_d import to_acknowledgment_dto
from app.lib.fet_forms.form_pdf import publish_form_pdf, remove_form_pdf
from app.lib.fet_forms.form_pdf_html import (
    DISSENT_TITLE,
    SYNOPSIS_TITLE,
    form_c_html,
    form_d_html,
    synopsis_html,
)
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_additional_by_review_id,
    find_own_additional,
)
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_by_review_id as find_comprehensive,
)
from app.repositories.fet_forms.course_observation_repository import (
    find_by_id as find_observation,
)
from app.repositories.fet_forms.course_observation_repository import (
    find_by_review_id as find_observations,
)
from app.repositories.fet_forms.form_d_acknowledgment_repository import (
    find_form_d_acknowledgments,
)
from app.repositories.fet_forms.form_pdf_repository import (
    COMPREHENSIVE_PDF,
    OBSERVATION_PDF,
    SYNOPSIS_PDF,
)
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.fet_forms.review_synopsis_repository import find_at_forward, find_synopsis_text


async def refresh_observation_pdf(observation_id):
    row = await find_observation(observation_id)

    if not row or row.get("status") != "submitted" or row.get("source") != "form":
        return

    html = form_c_html(row["payload"], {
        "reviewerName": row.get("observer_name"),
        "evidence": row.get("evidence") or [],
    })
    folder = await folder_for_review(row["review_id"], OBSERVATIONS)

    await publish_form_pdf(OBSERVATION_PDF, row["id"], html, folder, observation_pdf_name(row))


async def refresh_group_comprehensive_pdf(review_id):
    row = await find_comprehensive(review_id)

    if not row or row.get("status") != "submitted":
        return

    if row.get("source") != "form":
        await remove_form_pdf(COMPREHENSIVE_PDF, row["id"])
        return

    acknowledgments = [
        to_acknowledgment_dto(item) for item in await find_form_d_acknowledgments(review_id)
    ]
    html = form_d_html(row["payload"], {"acknowledgments": acknowledgments})
    folder = await folder_for_review(review_id, COMPREHENSIVE)

    await publish_form_pdf(COMPREHENSIVE_PDF, row["id"], html, folder, "Form D Comprehensive Review.pdf")


async def refresh_dissent_pdf(review_id, owner_faculty_id):
    row = await find_own_additional(review_id, owner_faculty_id)

    if not row or row.get("status") != "submitted":
        return

    if row.get("source") != "form":
        await remove_form_pdf(COMPREHENSIVE_PDF, row["id"])
        return

    owner = row.get("owner_name") or "FET member"
    html = form_d_html(row["payload"], {
        "title": DISSENT_TITLE,
        "subtitle": f"Dissenting review by {owner}",
    })
    folder = await folder_for_review(review_id, COMPREHENSIVE)

    await publish_form_pdf(COMPREHENSIVE_PDF, row["id"], html, folder, f"Form D Dissenting Review - {owner}.pdf")


async def refresh_synopsis_pdf(review_id):
    text = await find_synopsis_text(review_id)

    if not text.strip():
        await remove_form_pdf(SYNOPSIS_PDF, review_id)
        return

    review = await find_review_form_context(review_id)

    if not review:
        return

    html = synopsis_html(text, {
        "candidateName": review.get("candidateName"),
        "reviewLabel": review_folder_name(review.get("reviewType"), review.get("dateStarted")),
    })
    folder = await folder_for_review(review_id, SYNOPSIS)

    await publish_form_pdf(SYNOPSIS_PDF, review_id, html, folder, f"{SYNOPSIS_TITLE}.pdf")


async def refresh_fet_packet_pdfs(review_id):
    for row in await find_observations(review_id):
        if row.get("status") == "submitted":
            await refresh_observation_pdf(row["id"])

    await refresh_group_comprehensive_pdf(review_id)

    for row in await find_additional_by_review_id(review_id):
        await refresh_dissent_pdf(review_id, row["owner_faculty_id"])


# The A&T letter PDF is built when the packet goes to the Provost, so only a sent packet has one to refresh.
async def refresh_review_pdfs(review_id):
    await refresh_fet_packet_pdfs(review_id)

    if await find_at_forward(review_id):
        await refresh_synopsis_pdf(review_id)


def observation_pdf_name(row):
    form_label = str(row.get("form_type") or "c1").upper()
    course = (row.get("payload") or {}).get("courseObserved") or "Course"
    observer = row.get("observer_name") or "Observer"

    return f"Form {form_label} Course Observation - {course} - {observer}.pdf"
