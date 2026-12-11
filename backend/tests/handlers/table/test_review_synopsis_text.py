import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.handlers.table import synopsis_handlers
from app.request_view import RequestView
from tests.handlers.table.packet_fakes import OPEN_LETTER, REVIEW
from tests.handlers.table.synopsis_modules import ACTING_MODULES, patch_synopsis


@pytest.fixture
def synopsis(monkeypatch, act_as):
    act_as("atc", *ACTING_MODULES)
    mocks = SimpleNamespace(
        review_exists=AsyncMock(return_value=True),
        find_letter_lock=AsyncMock(return_value=OPEN_LETTER),
        find_synopsis=AsyncMock(return_value=None),
        find_synopsis_text=AsyncMock(return_value=""),
        save_synopsis_text=AsyncMock(),
        find_review_form_context=AsyncMock(return_value=REVIEW),
        record_audit=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        patch_synopsis(monkeypatch, name, mock)

    return mocks


def save(body, review_id="7"):
    req = RequestView(params={"reviewId": review_id}, body=body)

    return asyncio.run(synopsis_handlers.handle_put_synopsis_text(req))


def test_a_t_saves_trimmed_synopsis_text(synopsis):
    result = save({"text": "  Strong teaching record.  "})

    assert result == {"status": 200, "json": {"text": "Strong teaching record."}}
    synopsis.save_synopsis_text.assert_awaited_once_with(7, "Strong teaching record.", 3)
    synopsis.record_audit.assert_awaited_once()


def test_unchanged_text_is_not_saved_or_audited(synopsis):
    synopsis.find_synopsis_text.return_value = "Same"

    save({"text": "Same"})

    synopsis.save_synopsis_text.assert_not_awaited()
    synopsis.record_audit.assert_not_awaited()


def test_letter_cannot_change_after_the_packet_is_sent(synopsis):
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isAtForward": True}

    with pytest.raises(HttpError) as error:
        save({"text": "Late notes"})

    assert error.value.status_code == 409
    synopsis.save_synopsis_text.assert_not_awaited()


def test_saving_text_for_a_missing_review_is_not_found(synopsis):
    synopsis.find_letter_lock.return_value = None

    with pytest.raises(HttpError) as error:
        save({"text": "Notes"})

    assert error.value.status_code == 404


@pytest.mark.parametrize("handler_name", ["handle_post_synopsis", "handle_delete_synopsis"])
def test_file_cannot_change_after_the_packet_is_sent(synopsis, handler_name):
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isAtForward": True}
    handler = getattr(synopsis_handlers, handler_name)

    with pytest.raises(HttpError) as error:
        asyncio.run(handler(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 409


def test_letter_cannot_change_after_the_review_ended_early(synopsis):
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isEndedEarly": True}

    with pytest.raises(HttpError) as error:
        save({"text": "Late notes"})

    assert error.value.status_code == 409
    assert "ended early" in str(error.value)
    synopsis.save_synopsis_text.assert_not_awaited()


@pytest.mark.parametrize("handler_name", ["handle_post_synopsis", "handle_delete_synopsis"])
def test_file_cannot_change_after_the_review_ended_early(synopsis, handler_name):
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isEndedEarly": True}
    handler = getattr(synopsis_handlers, handler_name)

    with pytest.raises(HttpError) as error:
        asyncio.run(handler(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 409


@pytest.mark.parametrize("body", [{}, {"text": None}, {"text": 5}, {"text": "x" * 20001}])
def test_text_must_be_a_string_within_the_limit(synopsis, body):
    with pytest.raises(HttpError) as error:
        save(body)

    assert error.value.status_code == 400
    synopsis.save_synopsis_text.assert_not_awaited()


@pytest.mark.parametrize("role_name", ["admin", "provost"])
def test_only_a_t_can_write_the_synopsis(synopsis, act_as, role_name):
    act_as(role_name)

    with pytest.raises(HttpError) as error:
        save({"text": "Notes"})

    assert error.value.status_code == 403


def test_get_returns_text_and_file(synopsis):
    synopsis.find_synopsis_text.return_value = "Notes"
    req = RequestView(params={"reviewId": "7"})

    result = asyncio.run(synopsis_handlers.handle_get_synopsis(req))

    assert result["json"] == {"file": None, "text": "Notes"}


def test_admin_can_read_the_synopsis_while_a_t_is_editing(synopsis, act_as):
    act_as("admin", *ACTING_MODULES)
    synopsis.find_synopsis_text.return_value = "Notes"

    result = asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert result["json"] == {"file": None, "text": "Notes"}


@pytest.mark.parametrize("role_name", ["provost", "president"])
def test_provost_and_president_cannot_read_the_synopsis_while_a_t_is_editing(synopsis, act_as, role_name):
    act_as(role_name, *ACTING_MODULES)

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 403
    assert "after the packet is sent" in str(error.value)


@pytest.mark.parametrize("role_name", ["provost", "president"])
def test_ending_the_review_early_does_not_release_the_synopsis(synopsis, act_as, role_name):
    act_as(role_name, *ACTING_MODULES)
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isEndedEarly": True}

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 403


@pytest.mark.parametrize("role_name", ["provost", "president"])
def test_provost_and_president_can_read_the_synopsis_after_the_packet_is_sent(synopsis, act_as, role_name):
    act_as(role_name, *ACTING_MODULES)
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isAtForward": True}
    synopsis.find_synopsis_text.return_value = "Notes"

    result = asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert result["json"] == {"file": None, "text": "Notes"}


def test_provost_gets_not_found_when_the_review_is_missing(synopsis, act_as):
    act_as("provost", *ACTING_MODULES)
    synopsis.find_letter_lock.return_value = None

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 404


@pytest.mark.parametrize("role_name", ["department_chair", "division_dean", "board_of_trustees", "fet_lead"])
def test_other_roles_cannot_read_the_synopsis(synopsis, act_as, role_name):
    act_as(role_name, *ACTING_MODULES)

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_get_synopsis(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 403


def test_admin_can_download_the_synopsis_file_while_a_t_is_editing(synopsis, act_as, monkeypatch):
    act_as("admin", *ACTING_MODULES)
    synopsis.find_synopsis.return_value = {"name": "letter.pdf", "file_path": "x/letter.pdf", "mime": "application/pdf"}
    patch_synopsis(monkeypatch, "read_file", AsyncMock(return_value=b"pdf"))

    result = asyncio.run(synopsis_handlers.handle_get_synopsis_file(RequestView(params={"reviewId": "7"})))

    assert result["status"] == 200
    assert result["content"] == b"pdf"


@pytest.mark.parametrize("role_name", ["provost", "president"])
def test_provost_and_president_download_the_synopsis_file_only_after_the_packet_is_sent(
    synopsis, act_as, monkeypatch, role_name,
):
    act_as(role_name, *ACTING_MODULES)
    synopsis.find_synopsis.return_value = {"name": "letter.pdf", "file_path": "x/letter.pdf", "mime": "application/pdf"}
    patch_synopsis(monkeypatch, "read_file", AsyncMock(return_value=b"pdf"))

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_get_synopsis_file(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 403
    synopsis.find_letter_lock.return_value = {**OPEN_LETTER, "isAtForward": True}

    result = asyncio.run(synopsis_handlers.handle_get_synopsis_file(RequestView(params={"reviewId": "7"})))

    assert result["status"] == 200
    assert result["content"] == b"pdf"


@pytest.mark.parametrize("role_name", ["admin", "provost", "president"])
def test_admin_provost_and_president_cannot_upload_a_synopsis_file(synopsis, act_as, role_name):
    act_as(role_name, *ACTING_MODULES)

    with pytest.raises(HttpError) as error:
        asyncio.run(synopsis_handlers.handle_post_synopsis(RequestView(params={"reviewId": "7"})))

    assert error.value.status_code == 403
