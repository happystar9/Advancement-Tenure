import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.repositories.people import faculty_pool_repository
from app.repositories.people.faculty_pool_repository import (
    POOL_SQL,
    find_faculty_pool,
    to_pool_member,
)


def _row(**overrides):
    row = {
        "id": 7,
        "first_name": "Gregory",
        "last_name": "Wright",
        "department": "English",
        "division": "Humanities",
        "tenure_status": "Tenured",
        "rank": "Professor",
    }

    return {**row, **overrides}


def test_pool_member_carries_active_fet_count():
    member = to_pool_member(_row(active_fet_count=2))

    assert member["activeFetCount"] == 2
    assert member["name"] == "Gregory Wright"


def test_pool_member_defaults_count_to_zero_when_missing_or_null():
    assert to_pool_member(_row())["activeFetCount"] == 0
    assert to_pool_member(_row(active_fet_count=None))["activeFetCount"] == 0


def test_pool_sql_counts_only_fet_seats_not_yet_forwarded_to_at():
    assert "'fet_lead', 'fet_member'" in POOL_SQL
    assert "fet_forward IS NOT TRUE" in POOL_SQL
    assert "COUNT(DISTINCT fr.review_id)" in POOL_SQL
    assert "LEFT JOIN" in POOL_SQL


def test_find_faculty_pool_maps_every_row(monkeypatch):
    rows = [_row(active_fet_count=3), _row(id=8, first_name="Monica", last_name="Fleming")]
    monkeypatch.setattr(faculty_pool_repository, "query", AsyncMock(return_value=SimpleNamespace(rows=rows)))

    people = asyncio.run(find_faculty_pool())

    assert [person["activeFetCount"] for person in people] == [3, 0]


def test_pool_member_flags_atc_committee_members():
    assert to_pool_member(_row(is_atc_member=True))["isAtcMember"] is True
    assert to_pool_member(_row())["isAtcMember"] is False


def test_pool_sql_checks_for_an_active_atc_staff_role_by_email():
    assert "r.name = 'atc'" in POOL_SQL
    assert "sr.revoked_at IS NULL" in POOL_SQL
    assert "LOWER(s.email) = LOWER(f.email)" in POOL_SQL


def test_pool_sql_leaves_out_faculty_who_left_the_college():
    assert "WHERE f.left_on IS NULL" in POOL_SQL
