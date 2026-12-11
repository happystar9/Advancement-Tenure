from app.lib.review_types import goes_to_board

ENDED_EARLY_LABEL = "Ended early by admin"


def past_review_decision(review_type, outcomes):
    """The final decision shown on a past review. Board-bound reviews are decided by the Board,
    the rest by the President."""
    if outcomes.get("endedEarly"):
        return {"label": ENDED_EARLY_LABEL, "isApproved": False, "isEndedEarly": True}

    is_approved = outcomes.get("botApprove") if goes_to_board(review_type) else outcomes.get("presApprove")

    if is_approved:
        return {"label": "Approved", "isApproved": True, "isEndedEarly": False}

    return {"label": "Not approved", "isApproved": False, "isEndedEarly": False}
