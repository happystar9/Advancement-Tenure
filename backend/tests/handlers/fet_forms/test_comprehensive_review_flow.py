import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.fet_forms import comprehensive_review_flow as flow
from app.handlers.fet_forms.additional_comprehensive_review_handlers import ADDITIONAL_REVIEW
from app.handlers.fet_forms.comprehensive_review_handlers import GROUP_REVIEW
from app.request_view import RequestView

ACCESS = {"actor": {"id": 3}, "review": {"id": 7, "candidateId": 9}}
FORM_BODY = {"payload": "parsed elsewhere"}


def request(**extra):
    return RequestView(params={"reviewId": "7"}, query={}, body=FORM_BODY, **extra)


def stub_flow(monkeypatch, kind, existing):
    mocks = SimpleNamespace(
        save_draft=AsyncMock(return_value={"row": {"id": 21}, "unusedPaths": ["Reviews/old.pdf"]}),
        submit_row=AsyncMock(return_value={"id": 21}),
        record_audit=AsyncMock(),
        store_form_upload=AsyncMock(return_value=("Reviews/form.pdf", 11)),
        delete_unused_paths=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        monkeypatch.setattr(flow, name, mock)

    monkeypatch.setattr(flow, "require_letter_stance_unlocked", AsyncMock())
    monkeypatch.setattr(flow, "load_comprehensive_payload", AsyncMock(return_value={"record": 1}))
    monkeypatch.setattr(flow, "parse_form_d_payload", lambda _body: {"criteria": {}})
    monkeypatch.setattr(flow, "form_d_submit_error", lambda _payload: None)
    monkeypatch.setattr(flow, "read_form_upload", lambda _file: {"name": "form", "docType": "pdf"})
    monkeypatch.setattr(flow, "folder_for_review", AsyncMock(return_value="Reviews"))
    mocks.kind = replace(
        kind,
        require_writer=AsyncMock(return_value=ACCESS),
        require_submitter=AsyncMock(return_value=ACCESS),
        find_own=AsyncMock(return_value=existing),
        refresh_pdf=AsyncMock(),
        notify_submitted=AsyncMock(),
    )

    return mocks


def audit_text(mocks):
    entry = mocks.record_audit.await_args.args[1]

    return entry["action"], entry["summary"]({"id": 3, "name": "Pat"})


@pytest.mark.parametrize(
    ("kind", "noun", "owner"),
    [(GROUP_REVIEW, "a comprehensive review", None), (ADDITIONAL_REVIEW, "an additional comprehensive review", 3)],
)
def test_first_form_save_starts_the_review(monkeypatch, kind, noun, owner):
    mocks = stub_flow(monkeypatch, kind, None)

    result = asyncio.run(flow.put_review(request(), mocks.kind))

    assert result == {"status": 201, "json": {"record": 1}}
    assert mocks.save_draft.await_args.kwargs["kind"] == kind.draft_kind
    assert mocks.save_draft.await_args.kwargs["owner_faculty_id"] == owner
    action, summary = audit_text(mocks)
    assert action == "add"
    assert f"started {noun}" in summary


@pytest.mark.parametrize("kind", [GROUP_REVIEW, ADDITIONAL_REVIEW])
def test_replacing_a_file_records_an_upload(monkeypatch, kind):
    mocks = stub_flow(monkeypatch, kind, {"id": 21, "status": "draft"})

    result = asyncio.run(flow.post_review_file(request(file=SimpleNamespace()), mocks.kind))

    assert result["status"] == 200
    mocks.store_form_upload.assert_awaited_once_with(
        {"name": "form", "docType": "pdf"}, "Reviews", ACCESS["review"], 3, flow.FORM_D_CATEGORY,
    )
    assert mocks.save_draft.await_args.kwargs["doc_id"] == 11
    mocks.delete_unused_paths.assert_awaited_once_with(mocks.save_draft.return_value)
    action, summary = audit_text(mocks)
    assert action == "edit"
    assert f"uploaded {kind.noun} file" in summary


@pytest.mark.parametrize("kind", [GROUP_REVIEW, ADDITIONAL_REVIEW])
def test_submit_refreshes_records_and_notifies(monkeypatch, kind):
    mocks = stub_flow(monkeypatch, kind, {"id": 21, "status": "draft", "source": "form"})

    asyncio.run(flow.submit_review(request(), mocks.kind))

    mocks.kind.require_submitter.assert_awaited_once()
    mocks.kind.refresh_pdf.assert_awaited_once_with(7, 3)
    mocks.kind.notify_submitted.assert_awaited_once_with(7, 3)
    assert f"submitted {kind.noun}" in audit_text(mocks)[1]


@pytest.mark.parametrize("kind", [GROUP_REVIEW, ADDITIONAL_REVIEW])
def test_submit_without_a_review_uses_the_kinds_not_found_message(monkeypatch, kind):
    mocks = stub_flow(monkeypatch, kind, None)

    with pytest.raises(HttpError) as error:
        asyncio.run(flow.submit_review(request(), mocks.kind))

    assert error.value.status_code == 404
    assert str(error.value) == kind.not_found


def test_kinds_keep_their_own_access_checks_and_wording():
    assert GROUP_REVIEW.stance == "comprehensive"
    assert GROUP_REVIEW.require_writer is not GROUP_REVIEW.require_submitter
    assert ADDITIONAL_REVIEW.stance == "additional"
    assert ADDITIONAL_REVIEW.require_writer is ADDITIONAL_REVIEW.require_submitter
    assert GROUP_REVIEW.not_found == "Comprehensive review not found"
    assert ADDITIONAL_REVIEW.not_found == "Additional comprehensive review not found"
