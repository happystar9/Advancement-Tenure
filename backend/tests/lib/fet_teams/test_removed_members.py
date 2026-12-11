import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.lib.fet_forms.member_role_label import member_role_label
from app.lib.fet_teams import removed_member_drafts as drafts
from app.repositories.fet_teams.fet_review_write import replace_fet_members

LEAD_ROLE = 1
MEMBER_ROLE = 2


def client_with(rows):
    return SimpleNamespace(query=AsyncMock(side_effect=[SimpleNamespace(rows=rows)] + [None] * 10))


def member_row(row_id, faculty_id, role_name="fet_member", removed_at=None):
    return {"id": row_id, "fac_id": faculty_id, "access_ends_at": "2027-05-01", "removed_at": removed_at, "role_name": role_name}


def statements(client):
    return [call.args[0] for call in client.query.await_args_list[1:]]


def replace(client, lead_id, member_ids):
    return asyncio.run(replace_fet_members(client, 7, lead_id, member_ids, LEAD_ROLE, MEMBER_ROLE))


def test_a_member_taken_off_is_marked_removed_not_deleted():
    client = client_with([member_row(10, 4, "fet_lead"), member_row(11, 5), member_row(12, 6)])

    removed = replace(client, 4, [4, 5])

    assert removed == [6]
    sql = statements(client)
    assert not any("DELETE" in text for text in sql)
    assert any("removed_at = NOW()" in text for text in sql)


def test_putting_a_removed_member_back_clears_the_mark():
    client = client_with([member_row(10, 4, "fet_lead"), member_row(12, 6, removed_at="2026-11-19")])

    removed = replace(client, 4, [4, 6])

    assert removed == []
    assert any("removed_at = NULL" in text for text in statements(client))


def test_an_already_removed_member_is_not_removed_again():
    client = client_with([member_row(10, 4, "fet_lead"), member_row(12, 6, removed_at="2026-11-19")])

    assert replace(client, 4, [4]) == []


def test_removed_members_drafts_are_deleted_and_files_released(monkeypatch):
    mocks = SimpleNamespace(
        find_draft_ids_for_member=AsyncMock(return_value=[31]),
        delete_all_evidence=AsyncMock(return_value=["Observations/evidence.pdf"]),
        delete_draft=AsyncMock(return_value={"unusedPaths": ["Observations/form.pdf"]}),
        has_draft_additional_review=AsyncMock(return_value=True),
        delete_own_additional_review=AsyncMock(return_value={"id": 9, "unusedPaths": ["Reviews/draft.pdf"]}),
        delete_file=AsyncMock(),
    )

    for name, mock in vars(mocks).items():
        monkeypatch.setattr(drafts, name, mock)

    asyncio.run(drafts.delete_removed_member_drafts(7, [6, 6]))

    mocks.delete_draft.assert_awaited_once_with(31)
    mocks.delete_own_additional_review.assert_awaited_once_with(7, 6)
    assert [call.args[0] for call in mocks.delete_file.await_args_list] == [
        "Observations/evidence.pdf",
        "Observations/form.pdf",
        "Reviews/draft.pdf",
    ]


def test_a_submitted_additional_review_is_kept(monkeypatch):
    monkeypatch.setattr(drafts, "find_draft_ids_for_member", AsyncMock(return_value=[]))
    monkeypatch.setattr(drafts, "has_draft_additional_review", AsyncMock(return_value=False))
    delete_review = AsyncMock()
    monkeypatch.setattr(drafts, "delete_own_additional_review", delete_review)

    asyncio.run(drafts.delete_removed_member_drafts(7, [6]))

    delete_review.assert_not_awaited()


def test_removed_members_work_is_labeled():
    assert member_role_label("fet_member", True) == "Removed from team"
    assert member_role_label("fet_lead") == "Lead"
    assert member_role_label("fet_member") == "Member"
