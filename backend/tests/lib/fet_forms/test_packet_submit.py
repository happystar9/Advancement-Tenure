from datetime import date

from app.handlers.fet_forms.post_packet import is_letter_shared_with_everyone, responses_allow_packet_submit

complete = {
    "candidate_response": True,
    "chair_response": True,
    "dean_response": True,
}
missing = {
    "candidate_response": True,
    "chair_response": False,
    "dean_response": True,
}
due = "2027-03-19"


def test_complete_responses_allow_submit_before_the_due_date():
    assert responses_allow_packet_submit(complete, due, today=date(2027, 3, 1)) is True


def test_a_missing_response_blocks_submit_before_the_due_date():
    assert responses_allow_packet_submit(missing, due, today=date(2027, 3, 18)) is False


def test_a_missing_response_still_blocks_submit_on_the_due_date():
    assert responses_allow_packet_submit(missing, due, today=date(2027, 3, 19)) is False


def test_a_missing_response_allows_submit_the_day_after_the_due_date():
    assert responses_allow_packet_submit(missing, due, today=date(2027, 3, 20)) is True


def test_no_due_date_blocks_submit_until_every_response_is_in():
    assert responses_allow_packet_submit(missing, None, today=date(2027, 3, 20)) is False


def test_the_packet_needs_the_letter_shared_with_all_three():
    shared = {"lorSentAt": "2027-03-01T18:00:00Z", "lorSentCandidate": True, "lorSentChair": True, "lorSentDean": True}

    assert is_letter_shared_with_everyone(shared) is True
    assert is_letter_shared_with_everyone({**shared, "lorSentDean": False}) is False
    assert is_letter_shared_with_everyone({**shared, "lorSentAt": None}) is False
    assert is_letter_shared_with_everyone(None) is False
