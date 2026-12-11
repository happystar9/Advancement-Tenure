import asyncio

from app.lib.fet_forms.form_d import to_comprehensive_payload
from app.lib.fet_forms.letter_file_lock import all_feedback_received
from app.lib.fet_forms.recommendation_letter import to_letter_payload, with_share
from app.lib.fet_forms.review_form_permissions import review_form_permissions
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_additional_by_review_id,
)
from app.repositories.fet_forms.comprehensive_review_repository import (
    find_by_review_id as find_comprehensive_by_review_id,
)
from app.repositories.fet_forms.form_d_acknowledgment_repository import (
    find_form_d_acknowledgments,
)
from app.repositories.fet_forms.letter_dissent_repository import find_dissent_letters
from app.repositories.fet_forms.letter_response_repository import (
    find_submitted_response_authors,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_by_review_id as find_letter_by_review_id,
)
from app.repositories.fet_forms.recommendation_letter_repository import (
    find_letter_agreements,
    find_letter_share,
)
from app.repositories.fet_forms.review_form_repository import find_review_form_context
from app.repositories.fet_forms.review_packet_repository import (
    PACKET_SUBMITTED,
    find_packet_lock_reason,
)


async def load_comprehensive_payload(req, review_id):
    row, additional_rows, acknowledgments, share, permissions = await asyncio.gather(
        find_comprehensive_by_review_id(review_id),
        find_additional_by_review_id(review_id),
        find_form_d_acknowledgments(review_id),
        find_letter_share(review_id),
        review_form_permissions(req, review_id),
    )
    payload = to_comprehensive_payload(row, acknowledgments, additional_rows)

    return {**payload, "isLetterSent": bool(share and share.get("lor_sent_at")), **permissions}


async def load_letter_payload(req, review_id):
    (
        row,
        agreements,
        share,
        dissent_letters,
        packet_reason,
        review,
        authors,
    ) = await asyncio.gather(
        find_letter_by_review_id(review_id),
        find_letter_agreements(review_id),
        find_letter_share(review_id),
        find_dissent_letters(review_id),
        find_packet_lock_reason(review_id),
        find_review_form_context(review_id),
        find_submitted_response_authors(review_id),
    )
    permissions = await review_form_permissions(req, review_id)
    payload = with_share(
        to_letter_payload(
            row,
            agreements,
            dissent_rows=dissent_letters,
            is_packet_submitted=packet_reason == PACKET_SUBMITTED,
            is_packet_closed=packet_reason is not None,
            all_feedback_received=all_feedback_received(review, authors),
        ),
        share,
    )

    return {**(payload or {}), **permissions}
