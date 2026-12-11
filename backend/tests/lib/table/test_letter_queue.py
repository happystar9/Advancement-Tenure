from app.lib.table.letter_queue import (
    is_letter_shared_with,
    letter_queue_fields,
    own_response_status,
    response_status_label,
    waiting_on,
)

SENT = {"letterSentAt": "2027-03-18T15:00:00Z", "isLetterSentChair": True, "isLetterSentDean": False}


def progress(candidate=False, chair=False, dean=False):
    return {
        "candidate": {"isSent": True, "isSubmitted": candidate},
        "chair": {"isSent": True, "isSubmitted": chair},
        "dean": {"isSent": True, "isSubmitted": dean},
    }


def test_letter_is_not_shared_before_it_is_sent():
    assert is_letter_shared_with({"isLetterSentChair": True}, "department_chair") is False


def test_letter_is_shared_only_with_the_roles_it_was_sent_to():
    assert is_letter_shared_with(SENT, "department_chair") is True
    assert is_letter_shared_with(SENT, "division_dean") is False


def test_admin_sees_every_sent_letter():
    assert is_letter_shared_with(SENT, "admin") is True


def test_own_response_status_tracks_drafts_and_submissions():
    assert own_response_status(None) == "not-started"
    assert own_response_status({"is_submitted": False}) == "draft"
    assert own_response_status({"is_submitted": True}) == "submitted"


def test_unanswered_shared_letter_needs_action():
    fields = letter_queue_fields(SENT, "department_chair", None, progress())

    assert fields["isLetterShared"] is True
    assert fields["letterReceived"] == "2027-03-18"
    assert fields["status"] == "Waiting on you, Candidate, and Dean"
    assert fields["isNeedsAction"] is True


def test_draft_response_still_needs_action():
    fields = letter_queue_fields(
        SENT,
        "department_chair",
        {"is_submitted": False, "updated_at": "2027-04-01T09:00:00Z"},
        progress(candidate=True, dean=True),
    )

    assert fields["status"] == "Waiting on you"
    assert fields["isAllResponsesIn"] is False
    assert fields["ownResponseSavedAt"] == "2027-04-01"
    assert fields["isNeedsAction"] is True


def test_submitted_response_clears_the_action():
    fields = letter_queue_fields(
        SENT,
        "department_chair",
        {"is_submitted": True, "updated_at": "2027-03-28T09:00:00Z"},
        progress(chair=True),
    )

    assert fields["status"] == "Waiting on Candidate and Dean"
    assert fields["isAllResponsesIn"] is False
    assert fields["isNeedsAction"] is False
    assert fields["isFinished"] is True


def test_letter_not_shared_with_viewer_waits_for_the_fet():
    fields = letter_queue_fields(SENT, "division_dean", None, progress())

    assert fields["status"] == "Awaiting FET letter"
    assert fields["letterReceived"] is None
    assert fields["isNeedsAction"] is False
    assert fields["isFinished"] is False


def test_all_responses_in_once_everyone_submits():
    fields = letter_queue_fields(
        SENT,
        "department_chair",
        {"is_submitted": True, "updated_at": "2027-03-28T09:00:00Z"},
        progress(candidate=True, chair=True, dean=True),
    )

    assert fields["status"] == "All responses in"
    assert fields["isAllResponsesIn"] is True


def test_waiting_on_skips_parties_the_letter_was_not_sent_to():
    state = progress()
    state["dean"]["isSent"] = False

    assert waiting_on(state, "chair", True) == ["Candidate"]


def test_admin_sees_every_outstanding_party_by_name():
    assert waiting_on(progress(chair=True), None, False) == ["Candidate", "Dean"]


def test_response_status_label_lists_who_is_outstanding():
    assert response_status_label([]) == "All responses in"
    assert response_status_label(["you"]) == "Waiting on you"
    assert response_status_label(["you", "Dean"]) == "Waiting on you and Dean"
    assert response_status_label(["you", "Candidate", "Dean"]) == "Waiting on you, Candidate, and Dean"


def test_responses_close_once_the_packet_goes_to_a_t():
    fields = letter_queue_fields({**SENT, "isFetForward": True}, "department_chair", None, progress())

    assert fields["status"] == "Responses closed"
    assert fields["isResponsesClosed"] is True
    assert fields["isNeedsAction"] is False
    assert fields["isFinished"] is True


def test_responses_close_when_the_review_ends_early():
    draft = {"is_submitted": False, "updated_at": "2027-04-01T09:00:00Z"}
    fields = letter_queue_fields({**SENT, "endedEarlyAt": "2027-04-02"}, "department_chair", draft, progress())

    assert fields["status"] == "Responses closed"
    assert fields["isNeedsAction"] is False
    assert fields["isFinished"] is True


def test_closed_review_not_shared_with_viewer_still_waits_for_the_fet():
    fields = letter_queue_fields({**SENT, "isFetForward": True}, "division_dean", None, progress())

    assert fields["status"] == "Awaiting FET letter"
    assert fields["isFinished"] is False
