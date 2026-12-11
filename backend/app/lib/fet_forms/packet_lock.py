"""One rule for everything in the FET packet: it closes once the packet goes to A&T or the review is ended early."""

from app.errors import HttpError
from app.repositories.fet_forms.review_packet_repository import (
    PACKET_SUBMITTED,
    find_packet_lock_reason,
    lock_packet_row,
)


def packet_closed_message(reason, action):
    if reason == PACKET_SUBMITTED:
        return f"Cannot {action} after the FET packet is submitted"

    return f"Cannot {action} after the review was ended early"


def raise_if_packet_closed(reason, action):
    if reason:
        raise HttpError(409, packet_closed_message(reason, action))


async def is_packet_closed(review_id):
    return await find_packet_lock_reason(review_id) is not None


async def require_packet_open(review_id, action):
    raise_if_packet_closed(await find_packet_lock_reason(review_id), action)


async def lock_packet_open(client, review_id, action):
    """Locks the review row in the caller's transaction, then raises 409 if the packet is closed."""
    raise_if_packet_closed(await lock_packet_row(client, review_id), action)
