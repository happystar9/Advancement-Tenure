from app.lib.table.table_rows import to_review_table_row
from app.lib.table.table_status import at_status, faculty_next_step, faculty_status, review_status, review_step

AT_A_T = {"type": "tenure", "fetLeadName": "Pat Holt", "isFetForward": True}
WITH_PROVOST = {**AT_A_T, "isAtForward": True, "atChangedAt": "2027-03-01"}
PROVOST_RECOMMENDED = {**WITH_PROVOST, "isProvostForward": True, "provostChangedAt": "2027-03-05"}
PROVOST_DECLINED = {**WITH_PROVOST, "isProvostForward": False, "provostChangedAt": "2027-03-05"}


def test_labels_follow_the_packet_to_a_t():
    assert review_step(AT_A_T) == "A&T"
    assert review_status(AT_A_T) == "At A&T"
    assert faculty_status(AT_A_T) == "In A&T"
    assert at_status(AT_A_T) == "In A&T"
    assert faculty_next_step(AT_A_T) == "A&T"


def test_labels_follow_the_packet_to_the_provost_and_president():
    assert review_step(WITH_PROVOST) == "Provost"
    assert review_status(WITH_PROVOST) == "At Provost"
    assert faculty_status(WITH_PROVOST) == "With Provost"
    assert at_status(WITH_PROVOST) == "Provost"


def test_a_provost_dont_recommend_still_waits_on_the_president():
    for review in (PROVOST_RECOMMENDED, PROVOST_DECLINED):
        assert review_step(review) == "President"
        assert review_status(review) == "Forwarded"
        assert faculty_status(review) == "With President"
        assert at_status(review) == "President"


def test_labels_before_a_t_stay_with_the_fet():
    in_fet = {"type": "tenure", "fetLeadName": "Pat Holt"}

    assert review_status(in_fet) == "In review"
    assert faculty_status(in_fet) == "In FET"
    assert at_status(in_fet) == "—"
    assert faculty_next_step(in_fet) == "Faculty Evaluation Team in progress"


def test_ended_early_reviews_count_as_finished_for_the_current_scope():
    ended = to_review_table_row({"id": 4, "reviewType": "tenure", "endedEarlyAt": "2027-02-01"})
    open_review = to_review_table_row({"id": 5, "reviewType": "tenure"})
    sent = to_review_table_row({"id": 6, "reviewType": "tenure", "isFetForward": True})

    assert ended["isFinished"] is True
    assert open_review["isFinished"] is False
    assert sent["isFinished"] is True
