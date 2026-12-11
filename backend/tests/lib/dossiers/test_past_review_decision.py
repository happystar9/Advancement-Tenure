import pytest

from app.lib.dossiers.past_review_decision import past_review_decision

ENDED = {"label": "Ended early by admin", "isApproved": False, "isEndedEarly": True}
APPROVED = {"label": "Approved", "isApproved": True, "isEndedEarly": False}
NOT_APPROVED = {"label": "Not approved", "isApproved": False, "isEndedEarly": False}


@pytest.mark.parametrize("review_type, outcomes, expected", [
    ("tenure", {"endedEarly": True, "presApprove": True}, ENDED),
    ("tenure", {"presApprove": True, "botApprove": True}, APPROVED),
    ("tenure", {"presApprove": True, "botApprove": False}, NOT_APPROVED),
    ("advancement_+_interim", {"presApprove": True, "botApprove": False}, NOT_APPROVED),
    ("interim", {"presApprove": True, "botApprove": False}, APPROVED),
    ("interim", {"presApprove": False}, NOT_APPROVED),
])
def test_board_reviews_are_decided_by_the_board_and_the_rest_by_the_president(review_type, outcomes, expected):
    assert past_review_decision(review_type, outcomes) == expected
