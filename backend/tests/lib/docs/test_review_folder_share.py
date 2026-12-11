import asyncio
from unittest.mock import AsyncMock

import pytest

from app.lib.docs import review_sharepoint_grant as share


@pytest.mark.parametrize("role_name", ["provost", "president"])
def test_everyone_in_the_role_is_shared_the_review_folder(monkeypatch, role_name):
    granted = []
    find_staff = AsyncMock(return_value=[{"email": f"{role_name}@college.edu"}])

    monkeypatch.setattr(share, "find_staff_by_role_name", find_staff)
    monkeypatch.setattr(share, "review_files_folder", AsyncMock(return_value="Jane Doe/Reviews/FET Tenure 2026"))
    monkeypatch.setattr(share, "grant_readers", lambda folder, emails: granted.append((folder, emails)))

    asyncio.run(share.share_review_folder_with_role(7, role_name))

    find_staff.assert_awaited_once_with(role_name)
    assert granted == [("Jane Doe/Reviews/FET Tenure 2026", [f"{role_name}@college.edu"])]


def test_a_failed_share_does_not_raise(monkeypatch):
    def fail(_folder, _emails):
        raise OSError("Graph is down")

    monkeypatch.setattr(share, "find_staff_by_role_name", AsyncMock(return_value=[{"email": "president@college.edu"}]))
    monkeypatch.setattr(share, "review_files_folder", AsyncMock(return_value="Jane Doe/Reviews/FET Tenure 2026"))
    monkeypatch.setattr(share, "grant_readers", fail)

    asyncio.run(share.share_review_folder_with_role(7, "president"))
