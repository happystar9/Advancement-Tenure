# Reviews that go through the whole A&T process with a Faculty Evaluation Team.
FET_REVIEW_TYPES = frozenset({
    "advancement",
    "tenure",
    "advancement_+_tenure",
    "interim",
    "advancement_+_interim",
})

# FET reviews that go on to the Board of Trustees after the President; interim stops at the President.
BOARD_REVIEW_TYPES = frozenset({
    "advancement",
    "tenure",
    "advancement_+_tenure",
    "advancement_+_interim",
})


def goes_to_board(review_type):
    return review_type in BOARD_REVIEW_TYPES
