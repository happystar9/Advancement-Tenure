from app.db import query

PACKET_FORWARDS_SQL = "SELECT fet_forward, at_forward FROM review WHERE id = $1"


async def find_packet_forwards(review_id):
    """Returns {"fet_forward", "at_forward"} for a review, or None when it does not exist."""
    result = await query(PACKET_FORWARDS_SQL, [review_id])

    return result.rows[0] if result.rows else None
