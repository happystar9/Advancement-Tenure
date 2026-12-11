from app.lib.fet_forms.viewer_filter import (
    is_candidate_viewer,
    is_doc_visible_to_viewer,
    is_letter_released,
    released_comprehensive,
    released_letter,
    review_viewer,
    submitted_observations,
    visible_docs,
)

CANDIDATE_ID = 42
CHAIR_ID = 8
NOT_SENT = {
    "lor_sent_candidate": False,
    "lor_sent_chair": False,
    "lor_sent_dean": False,
    "lor_sent_at": None,
}
SENT_TO_ALL = {
    "lor_sent_candidate": True,
    "lor_sent_chair": True,
    "lor_sent_dean": True,
    "lor_sent_at": "2026-12-01T00:00:00Z",
}


def acting(role_name, faculty_id=None, is_admin=False):
    return {"faculty_id": faculty_id, "role_name": role_name, "is_admin": is_admin}


CANDIDATE = review_viewer(acting("faculty_member", CANDIDATE_ID), CANDIDATE_ID)
CHAIR = review_viewer(acting("department_chair", CHAIR_ID), CANDIDATE_ID)
DEAN = review_viewer(acting("division_dean", 9), CANDIDATE_ID)
ATC = review_viewer(acting("atc"), CANDIDATE_ID)
PROVOST = review_viewer(acting("provost"), CANDIDATE_ID)
PRESIDENT = review_viewer(acting("president"), CANDIDATE_ID)
BOARD = review_viewer(acting("board_of_trustees"), CANDIDATE_ID)
FILTERED_VIEWERS = (CANDIDATE, CHAIR, DEAN, ATC)


def viewer_kind(role_name, faculty_id=None):
    viewer = review_viewer(acting(role_name, faculty_id), CANDIDATE_ID)

    return viewer["kind"] if viewer else None


def link(kind, **fields):
    return {"kind": kind, **NOT_SENT, **fields}


def test_the_candidate_is_the_viewer_only_when_ids_match():
    assert is_candidate_viewer({"faculty_id": 42}, "42")
    assert not is_candidate_viewer({"faculty_id": 7}, 42)
    assert not is_candidate_viewer({"faculty_id": None}, 42)
    assert not is_candidate_viewer({"faculty_id": 42}, None)


def test_chair_dean_and_staff_are_filtered():
    assert viewer_kind("department_chair", CHAIR_ID) == "office"
    assert viewer_kind("division_dean", 9) == "office"

    for role_name in ("atc", "provost", "president", "board_of_trustees"):
        assert viewer_kind(role_name) == "staff"


def test_admins_and_the_fet_see_everything():
    assert review_viewer(acting("admin", is_admin=True), CANDIDATE_ID) is None
    assert review_viewer(acting("provost", is_admin=True), CANDIDATE_ID) is None
    assert review_viewer(acting("fet_lead", 3), CANDIDATE_ID) is None
    assert review_viewer(acting("fet_member", 3), CANDIDATE_ID) is None


def test_admin_acting_as_a_chair_is_filtered_like_a_chair():
    assert review_viewer(acting("department_chair", CHAIR_ID, is_admin=False), CANDIDATE_ID) == CHAIR


def test_the_candidate_rules_win_when_a_chair_is_the_candidate():
    assert viewer_kind("department_chair", CANDIDATE_ID) == "candidate"


def test_each_viewer_reads_their_own_sent_flag():
    assert is_letter_released({"lorSentCandidate": True}, CANDIDATE)
    assert not is_letter_released({"lorSentCandidate": True}, CHAIR)
    assert is_letter_released({"lorSentChair": True}, CHAIR)
    assert is_letter_released({"lor_sent_dean": True}, DEAN)
    assert not is_letter_released({"lor_sent_chair": True}, DEAN)
    assert is_letter_released({"lorSentAt": "2026-12-01"}, ATC)
    assert not is_letter_released(NOT_SENT, ATC)
    assert not is_letter_released(None, CHAIR)


def test_draft_observations_are_hidden():
    rows = [{"id": 1, "status": "draft"}, {"id": 2, "status": "submitted"}]

    assert submitted_observations(rows) == [{"id": 2, "status": "submitted"}]


def test_draft_comprehensive_review_is_hidden():
    payload = {"record": {"status": "draft"}, "additionalReviews": [], "acknowledgments": []}

    assert released_comprehensive(payload, is_released=True)["record"] is None


def test_submitted_comprehensive_review_is_shown_with_member_acknowledgments():
    acknowledgments = [{"facultyId": "3", "status": "agreed"}]
    payload = {"record": {"status": "submitted"}, "additionalReviews": [], "acknowledgments": acknowledgments}

    result = released_comprehensive(payload, is_released=False)

    assert result["record"] == {"status": "submitted"}
    assert result["acknowledgments"] == acknowledgments


def test_submitted_additional_review_waits_for_the_letter_release():
    payload = {
        "record": None,
        "additionalReviews": [{"id": 1, "status": "submitted"}, {"id": 2, "status": "draft"}],
    }

    assert released_comprehensive(payload, is_released=False)["additionalReviews"] == []
    assert released_comprehensive(payload, is_released=True)["additionalReviews"] == [{"id": 1, "status": "submitted"}]


def test_unreleased_letter_is_emptied_but_member_votes_stay():
    agreements = [{"facultyId": "3", "status": "disagreed"}]
    payload = {
        "id": 9,
        "docId": 50,
        "name": "Letter.pdf",
        "agreements": agreements,
        "dissentLetters": [{"docId": 51}],
    }

    result = released_letter(payload, is_released=False)

    assert result["id"] is None
    assert result["docId"] is None
    assert result["name"] is None
    assert result["dissentLetters"] == []
    assert result["agreements"] == agreements


def test_released_letter_is_shown_with_votes_and_dissent():
    payload = {"id": 9, "docId": 50, "agreements": [{"status": "agreed"}], "dissentLetters": [{"docId": 51}]}

    assert released_letter(payload, is_released=True) == payload


def test_doc_tied_to_no_review_is_visible_to_everyone():
    for viewer in FILTERED_VIEWERS:
        assert is_doc_visible_to_viewer([], viewer)


def test_draft_observation_files_and_evidence_are_hidden():
    for viewer in FILTERED_VIEWERS:
        assert not is_doc_visible_to_viewer([link("observation", is_submitted=False)], viewer)
        assert not is_doc_visible_to_viewer([link("observation_evidence", is_submitted=False)], viewer)
        assert is_doc_visible_to_viewer([link("observation", is_submitted=True)], viewer)
        assert is_doc_visible_to_viewer([link("observation_evidence", is_submitted=True)], viewer)


def test_draft_comprehensive_file_is_hidden():
    for viewer in FILTERED_VIEWERS:
        assert not is_doc_visible_to_viewer([link("comprehensive_group", is_submitted=False)], viewer)
        assert is_doc_visible_to_viewer([link("comprehensive_group", is_submitted=True)], viewer)


def test_unsent_letter_and_dissent_are_blocked():
    for viewer in FILTERED_VIEWERS:
        for kind in ("letter", "dissent"):
            assert not is_doc_visible_to_viewer([link(kind)], viewer)
            assert is_doc_visible_to_viewer([link(kind, **SENT_TO_ALL)], viewer)


def test_letter_sent_only_to_the_candidate_stays_hidden_from_the_chair():
    sent_to_candidate = link("letter", lor_sent_candidate=True, lor_sent_at="2026-12-01")

    assert is_doc_visible_to_viewer([sent_to_candidate], CANDIDATE)
    assert not is_doc_visible_to_viewer([sent_to_candidate], CHAIR)
    assert not is_doc_visible_to_viewer([sent_to_candidate], DEAN)


def test_additional_review_file_needs_submit_and_release():
    for viewer in FILTERED_VIEWERS:
        assert not is_doc_visible_to_viewer([link("comprehensive_additional", is_submitted=True)], viewer)
        assert not is_doc_visible_to_viewer(
            [link("comprehensive_additional", is_submitted=False, **SENT_TO_ALL)], viewer,
        )
        assert is_doc_visible_to_viewer(
            [link("comprehensive_additional", is_submitted=True, **SENT_TO_ALL)], viewer,
        )


def test_draft_response_attachment_is_hidden_from_everyone_but_its_author():
    draft = link("response", is_submitted=False, author_id=5, is_superseded=False)
    submitted = link("response", is_submitted=True, author_id=5, is_superseded=False)

    for viewer in FILTERED_VIEWERS:
        assert not is_doc_visible_to_viewer([draft], viewer)
        assert is_doc_visible_to_viewer([submitted], viewer)


def test_viewers_always_see_their_own_response_attachment():
    assert is_doc_visible_to_viewer(
        [link("response", is_submitted=False, author_id=CANDIDATE_ID, is_superseded=False)], CANDIDATE,
    )
    assert is_doc_visible_to_viewer(
        [link("response", is_submitted=False, author_id=CHAIR_ID, is_superseded=False)], CHAIR,
    )


def test_superseded_response_is_hidden_from_the_candidate_only():
    superseded = link("response", is_submitted=True, author_id=5, is_superseded=True)

    assert not is_doc_visible_to_viewer([superseded], CANDIDATE)
    assert is_doc_visible_to_viewer([superseded], CHAIR)
    assert is_doc_visible_to_viewer([superseded], ATC)


def test_the_synopsis_stays_with_a_t_until_the_packet_is_sent():
    draft = link("synopsis", author_id=5, at_forward=False)
    sent = link("synopsis", author_id=5, at_forward=True)

    for viewer in (CANDIDATE, CHAIR, DEAN, BOARD):
        assert not is_doc_visible_to_viewer([draft], viewer)
        assert not is_doc_visible_to_viewer([sent], viewer)

    assert is_doc_visible_to_viewer([draft], ATC)
    assert is_doc_visible_to_viewer([sent], ATC)
    assert not is_doc_visible_to_viewer([draft], PROVOST)
    assert is_doc_visible_to_viewer([sent], PROVOST)
    assert not is_doc_visible_to_viewer([draft], PRESIDENT)
    assert is_doc_visible_to_viewer([sent], PRESIDENT)


def test_other_review_documents_show_to_the_candidate_only_when_they_uploaded_them():
    assert not is_doc_visible_to_viewer([link("review_doc", author_id=5, **SENT_TO_ALL)], CANDIDATE)
    assert is_doc_visible_to_viewer([link("review_doc", author_id=CANDIDATE_ID)], CANDIDATE)
    assert is_doc_visible_to_viewer([link("review_doc", author_id=5)], DEAN)


def test_visible_docs_keeps_only_visible_docs():
    docs = [{"id": 1}, {"id": 2}, {"id": 3}]
    links = {
        2: [link("observation", is_submitted=False)],
        3: [link("letter", **SENT_TO_ALL)],
    }

    assert visible_docs(docs, links, CHAIR) == [{"id": 1}, {"id": 3}]


def test_a_chair_or_dean_file_kept_on_a_new_version_stays_visible():
    old = link("response", is_submitted=True, author_id=5, is_superseded=True)
    current = link("response", is_submitted=True, author_id=5, is_superseded=False)
    draft = link("response", is_submitted=False, author_id=5, is_superseded=False)

    assert is_doc_visible_to_viewer([old, current], CANDIDATE)
    assert is_doc_visible_to_viewer([current, draft], CANDIDATE)
    assert not is_doc_visible_to_viewer([old, draft], CANDIDATE)


def test_a_response_file_on_a_draft_version_only_stays_hidden_from_offices():
    draft = link("response", is_submitted=False, author_id=5, is_superseded=False)
    old = link("response", is_submitted=True, author_id=5, is_superseded=True)

    assert not is_doc_visible_to_viewer([draft], DEAN)
    assert is_doc_visible_to_viewer([old, draft], DEAN)
