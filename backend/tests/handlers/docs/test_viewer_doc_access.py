import asyncio
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.docs import document_handlers
from app.lib.docs import viewer_docs
from app.request_view import RequestView

CANDIDATE = {"facultyId": 42, "allowedRoles": ["faculty_member"], "activeRole": "faculty_member"}
FET_MEMBER = {"facultyId": 3, "allowedRoles": ["faculty_member"], "activeRole": "faculty_member"}
CHAIR = {"facultyId": 8, "allowedRoles": ["department_chair"], "activeRole": "department_chair"}
DEAN = {"facultyId": 9, "allowedRoles": ["division_dean"], "activeRole": "division_dean"}
ATC = {"staffId": 4, "allowedRoles": ["atc"], "activeRole": "atc"}
PROVOST = {"staffId": 2, "allowedRoles": ["provost"], "activeRole": "provost"}
PRESIDENT = {"staffId": 5, "allowedRoles": ["president"], "activeRole": "president"}
BOARD = {"staffId": 6, "allowedRoles": ["board_of_trustees"], "activeRole": "board_of_trustees"}
ADMIN = {"staffId": 1, "allowedRoles": ["admin"], "activeRole": "admin"}
FET_LEAD = {"facultyId": 3, "allowedRoles": ["fet_lead"], "activeRole": "fet_lead"}
DOC = {"id": 50, "faculty_id": 42, "name": "file.pdf", "file_path": "x/file.pdf"}
OPEN_REVIEW = 7
OTHER_REVIEW = 8


@pytest.fixture(autouse=True)
def fet_window_on_review_seven(monkeypatch):
    monkeypatch.setattr(viewer_docs.grants, "open_review_ids", AsyncMock(return_value={OPEN_REVIEW}))


def load_doc(monkeypatch, identity, links):
    monkeypatch.setattr(document_handlers, "find_doc_content", AsyncMock(return_value=DOC))
    monkeypatch.setattr(document_handlers, "require_review_access", AsyncMock())
    monkeypatch.setattr(viewer_docs, "find_doc_review_links", AsyncMock(return_value={50: links} if links else {}))
    req = RequestView(params={"docId": "50"}, query={}, body={}, identity=identity)

    return asyncio.run(document_handlers.load_viewable_doc(req))


def assert_blocked(monkeypatch, links, identity=CANDIDATE):
    with pytest.raises(HttpError) as failure:
        load_doc(monkeypatch, identity, links)

    assert failure.value.status_code == 403


def link(kind, **fields):
    return {
        "kind": kind,
        "lor_sent_candidate": False,
        "lor_sent_chair": False,
        "lor_sent_dean": False,
        "lor_sent_at": None,
        "review_id": OPEN_REVIEW,
        **fields,
    }


def test_candidate_downloads_their_own_dossier_doc(monkeypatch):
    assert load_doc(monkeypatch, CANDIDATE, []) == DOC


def test_candidate_cannot_download_a_draft_observation_file(monkeypatch):
    assert_blocked(monkeypatch, [link("observation", is_submitted=False)])


def test_candidate_cannot_download_draft_observation_evidence(monkeypatch):
    assert_blocked(monkeypatch, [link("observation_evidence", is_submitted=False)])


def test_candidate_cannot_download_a_draft_comprehensive_file(monkeypatch):
    assert_blocked(monkeypatch, [link("comprehensive_group", is_submitted=False)])


def test_candidate_cannot_download_an_unreleased_letter(monkeypatch):
    assert_blocked(monkeypatch, [link("letter")])


def test_candidate_cannot_download_a_dissent_before_release(monkeypatch):
    assert_blocked(monkeypatch, [link("dissent")])


def test_candidate_downloads_a_submitted_dissent_after_release(monkeypatch):
    assert load_doc(monkeypatch, CANDIDATE, [link("dissent", lor_sent_candidate=True)]) == DOC


def test_candidate_downloads_the_released_letter(monkeypatch):
    assert load_doc(monkeypatch, CANDIDATE, [link("letter", lor_sent_candidate=True)]) == DOC


def test_candidate_cannot_download_a_draft_chair_response_attachment(monkeypatch):
    assert_blocked(monkeypatch, [link("response", is_submitted=False, author_id=5, is_superseded=False)])


def test_candidate_downloads_a_submitted_chair_response_attachment(monkeypatch):
    links = [link("response", is_submitted=True, author_id=5, is_superseded=False)]

    assert load_doc(monkeypatch, CANDIDATE, links) == DOC


def test_candidate_cannot_download_the_synopsis(monkeypatch):
    assert_blocked(monkeypatch, [link("synopsis", author_id=42, at_forward=True)])


def test_chair_dean_and_board_cannot_download_the_synopsis(monkeypatch):
    for identity in (CHAIR, DEAN, BOARD):
        assert_blocked(monkeypatch, [link("synopsis", at_forward=True)], identity)


def test_fet_cannot_download_the_synopsis(monkeypatch):
    assert_blocked(monkeypatch, [link("synopsis", at_forward=True)], FET_LEAD)


def test_atc_and_admin_download_the_synopsis_while_it_is_still_being_edited(monkeypatch):
    synopsis = [link("synopsis", at_forward=False)]

    assert load_doc(monkeypatch, ATC, synopsis) == DOC
    assert load_doc(monkeypatch, ADMIN, synopsis) == DOC


def test_provost_and_president_cannot_download_the_synopsis_until_the_packet_is_sent(monkeypatch):
    for identity in (PROVOST, PRESIDENT):
        assert_blocked(monkeypatch, [link("synopsis", at_forward=False)], identity)
        assert load_doc(monkeypatch, identity, [link("synopsis", at_forward=True)]) == DOC


def test_fet_member_still_downloads_a_draft_observation_file(monkeypatch):
    assert load_doc(monkeypatch, FET_MEMBER, [link("observation", is_submitted=False)]) == DOC


def test_dossier_list_drops_hidden_review_docs_for_the_candidate(monkeypatch):
    docs = [{"id": 1}, {"id": 50}]
    monkeypatch.setattr(
        viewer_docs,
        "find_doc_review_links",
        AsyncMock(return_value={50: [link("observation", is_submitted=False)]}),
    )
    req = RequestView(params={}, query={}, body={}, identity=CANDIDATE)

    assert asyncio.run(viewer_docs.docs_for_viewer(req, 42, docs)) == [{"id": 1}]


def test_admins_skip_the_dossier_filter(monkeypatch):
    docs = [{"id": 1}, {"id": 50}]
    lookup = AsyncMock()
    monkeypatch.setattr(viewer_docs, "find_doc_review_links", lookup)
    req = RequestView(params={}, query={}, body={}, identity=ADMIN)

    assert asyncio.run(viewer_docs.docs_for_viewer(req, 42, docs)) == docs
    lookup.assert_not_awaited()


def test_fet_dossier_list_drops_the_synopsis_and_keeps_other_docs(monkeypatch):
    docs = [{"id": 1}, {"id": 50}, {"id": 60}]
    monkeypatch.setattr(
        viewer_docs,
        "find_doc_review_links",
        AsyncMock(return_value={
            50: [link("observation", is_submitted=False)],
            60: [link("synopsis", at_forward=True)],
        }),
    )
    req = RequestView(params={}, query={}, body={}, identity=FET_LEAD)

    assert asyncio.run(viewer_docs.docs_for_viewer(req, 42, docs)) == [{"id": 1}, {"id": 50}]


def test_chair_cannot_download_a_draft_observation_file(monkeypatch):
    assert_blocked(monkeypatch, [link("observation", is_submitted=False)], CHAIR)


def test_dean_cannot_download_a_draft_comprehensive_file(monkeypatch):
    assert_blocked(monkeypatch, [link("comprehensive_group", is_submitted=False)], DEAN)


def test_chair_cannot_download_the_letter_before_it_is_sent_to_them(monkeypatch):
    assert_blocked(monkeypatch, [link("letter")], CHAIR)


def test_dean_cannot_download_a_dissent_before_the_letter_is_sent(monkeypatch):
    assert_blocked(monkeypatch, [link("dissent")], DEAN)


def test_chair_downloads_the_letter_once_sent_to_them(monkeypatch):
    assert load_doc(monkeypatch, CHAIR, [link("letter", lor_sent_chair=True)]) == DOC


def test_dean_downloads_a_submitted_observation_file(monkeypatch):
    assert load_doc(monkeypatch, DEAN, [link("observation", is_submitted=True)]) == DOC


def test_dossier_list_drops_draft_review_docs_for_the_chair(monkeypatch):
    docs = [{"id": 1}, {"id": 50}]
    monkeypatch.setattr(
        viewer_docs,
        "find_doc_review_links",
        AsyncMock(return_value={50: [link("observation", is_submitted=False)]}),
    )
    req = RequestView(params={}, query={}, body={}, identity=CHAIR)

    assert asyncio.run(viewer_docs.docs_for_viewer(req, 42, docs)) == [{"id": 1}]


def test_fet_lead_downloads_a_draft_from_the_review_they_are_on(monkeypatch):
    assert load_doc(monkeypatch, FET_LEAD, [link("observation", is_submitted=False)]) == DOC


def test_fet_lead_cannot_download_a_draft_from_another_review_of_the_candidate(monkeypatch):
    for kind in ("observation", "observation_evidence", "comprehensive_group", "letter", "dissent"):
        assert_blocked(monkeypatch, [link(kind, review_id=OTHER_REVIEW)], FET_LEAD)


def test_fet_lead_downloads_the_candidates_own_dossier_doc(monkeypatch):
    assert load_doc(monkeypatch, FET_LEAD, []) == DOC


def test_fet_dossier_list_drops_docs_from_another_review(monkeypatch):
    docs = [{"id": 1}, {"id": 50}, {"id": 60}]
    monkeypatch.setattr(
        viewer_docs,
        "find_doc_review_links",
        AsyncMock(return_value={
            50: [link("observation", is_submitted=False)],
            60: [link("comprehensive_group", is_submitted=False, review_id=OTHER_REVIEW)],
        }),
    )
    req = RequestView(params={}, query={}, body={}, identity=FET_LEAD)

    assert asyncio.run(viewer_docs.docs_for_viewer(req, 42, docs)) == [{"id": 1}, {"id": 50}]
