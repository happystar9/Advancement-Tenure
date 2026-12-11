from app.db import query

PACKET_LOCK_SQL = "SELECT fet_forward, ended_early_at FROM review WHERE id = $1"

PACKET_SUBMITTED = "packet"
REVIEW_ENDED_EARLY = "ended"


def packet_lock_reason(row):
    """Why the packet is closed to the FET team: submitted to A&T, the review ended early, or None while open."""
    if row["fet_forward"]:
        return PACKET_SUBMITTED

    if row["ended_early_at"] is not None:
        return REVIEW_ENDED_EARLY

    return None


async def find_packet_lock_reason(review_id):
    result = await query(PACKET_LOCK_SQL, [review_id])

    if not result.rows:
        return None

    return packet_lock_reason(result.rows[0])


async def find_packet_submitted(review_id):
    """Returns whether the FET packet was submitted, or None when the review does not exist."""
    result = await query(PACKET_LOCK_SQL, [review_id])

    if not result.rows:
        return None

    return bool(result.rows[0]["fet_forward"])


async def is_packet_submitted(review_id):
    return bool(await find_packet_submitted(review_id))


async def lock_packet_row(client, review_id):
    """Locks the review row for the rest of the transaction and returns its packet lock reason."""
    result = await client.query(f"{PACKET_LOCK_SQL} FOR UPDATE", [review_id])

    if not result.rows:
        return None

    return packet_lock_reason(result.rows[0])
