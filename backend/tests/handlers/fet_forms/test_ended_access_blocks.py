from unittest.mock import AsyncMock

from app.handlers.fet_forms import post_packet
from app.handlers.fet_forms import recommendation_letter_handlers as letter_handlers
from app.request_view import RequestView
from tests.handler_result import run_handler

ACCESS = {"actor": {"id": 3}, "isAdmin": False, "review": {"id": 7}}
ENDED_MEMBER = {
    "faculty_id": 5,
    "name": "Jane Doe",
    "role_name": "fet_member",
    "lor_approval_status": None,
    "is_access_ended": True,
}
AGREED_LEAD = {"faculty_id": 3, "name": "Lead Person", "role_name": "fet_lead", "lor_approval_status": "agreed"}


def request():
    return RequestView(params={"reviewId": "7"}, query={}, body={})


def test_sharing_the_letter_names_a_member_whose_access_ended(monkeypatch):
    monkeypatch.setattr(letter_handlers, "require_recommendation_letter_writer", AsyncMock(return_value=ACCESS))
    monkeypatch.setattr(letter_handlers, "find_by_review_id", AsyncMock(return_value={"id": 1}))
    monkeypatch.setattr(letter_handlers, "find_letter_agreements", AsyncMock(return_value=[AGREED_LEAD, ENDED_MEMBER]))

    result = run_handler(letter_handlers.handle_post_letter_share(request()))

    assert result["status"] == 409
    assert "Waiting on Jane Doe, whose access has ended." in result["json"]["error"]
    assert "Ask an admin to extend it or remove them from the team." in result["json"]["error"]


def test_submitting_the_packet_names_a_member_whose_access_ended(monkeypatch):
    monkeypatch.setattr(post_packet, "require_recommendation_letter_writer", AsyncMock(return_value=ACCESS))
    monkeypatch.setattr(post_packet, "find_packet_submitted", AsyncMock(return_value=False))
    monkeypatch.setattr(post_packet, "find_letter", AsyncMock(return_value={"id": 1}))
    monkeypatch.setattr(post_packet, "find_letter_agreements", AsyncMock(return_value=[AGREED_LEAD, ENDED_MEMBER]))
    monkeypatch.setattr(post_packet, "find_form_d_acknowledgments", AsyncMock(return_value=[]))
    monkeypatch.setattr(post_packet, "find_observations", AsyncMock(return_value=[]))
    monkeypatch.setattr(post_packet, "find_comprehensive", AsyncMock(return_value=None))

    result = run_handler(post_packet.handle_post_packet(request()))

    assert result["status"] == 409
    assert result["json"]["error"].startswith("All FET members must agree or disagree with the letter")
    assert "Waiting on Jane Doe, whose access has ended." in result["json"]["error"]
