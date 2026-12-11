import asyncio
from unittest.mock import AsyncMock

import pytest

from app.handlers.table import get_faculty, get_reviews, table_viewer
from app.request_view import RequestView

FACULTY = [
    {"id": "1", "department": "English", "division": "Humanities"},
    {"id": "2", "department": "Biology", "division": "STEM"},
]

REVIEWS = [
    {"id": "31", "facultyId": "1", "department": "English", "division": "Humanities"},
    {"id": "32", "facultyId": "2", "department": "Biology", "division": "STEM"},
]


def acting_as(role_name, faculty_id, is_admin=False):
    return lambda _req: {"faculty_id": faculty_id, "staff_id": None, "role_name": role_name, "is_admin": is_admin}


@pytest.fixture
def office_record(monkeypatch):
    record = AsyncMock(return_value={"id": 9, "department": "Biology", "division": "STEM"})
    monkeypatch.setattr(table_viewer, "find_faculty_by_id", record)

    return record


@pytest.fixture
def faculty_endpoint(monkeypatch, office_record):
    def use_role(role_name, faculty_id, served_ids=()):
        monkeypatch.setattr(get_faculty, "acting_from_request", acting_as(role_name, faculty_id))
        monkeypatch.setattr(get_faculty, "find_all_faculty", AsyncMock(return_value=FACULTY))
        monkeypatch.setattr(get_faculty, "load_academic_semesters", AsyncMock(return_value=[]))
        monkeypatch.setattr(get_faculty, "to_faculty_table_row", lambda item, _semesters: dict(item))
        monkeypatch.setattr(get_faculty, "open_review_faculty_ids", AsyncMock(return_value=set(served_ids)))

    return use_role


@pytest.fixture
def reviews_endpoint(monkeypatch, office_record):
    def use_role(role_name, faculty_id, served_ids=()):
        monkeypatch.setattr(get_reviews, "acting_from_request", acting_as(role_name, faculty_id))
        monkeypatch.setattr(get_reviews, "find_all_reviews", AsyncMock(return_value=REVIEWS))
        monkeypatch.setattr(get_reviews, "load_academic_semesters", AsyncMock(return_value=[]))
        monkeypatch.setattr(get_reviews, "review_deadlines", lambda _item, _semesters: {"dossierDue": None})
        monkeypatch.setattr(get_reviews, "to_review_table_row", lambda item, **_options: dict(item))
        monkeypatch.setattr(get_reviews, "open_review_ids", AsyncMock(return_value=set(served_ids)))

    return use_role


def listed_ids(handler):
    result = asyncio.run(handler(RequestView(query={"allYears": "true"})))

    return [row["id"] for row in result["json"]["rows"]]


def test_faculty_list_shows_a_faculty_member_only_themselves(faculty_endpoint):
    faculty_endpoint("faculty_member", 2)

    assert listed_ids(get_faculty.handle_get_faculty) == ["2"]


def test_faculty_list_shows_a_chair_only_their_department(faculty_endpoint):
    faculty_endpoint("department_chair", 9)

    assert listed_ids(get_faculty.handle_get_faculty) == ["2"]


def test_faculty_list_shows_the_provost_no_one(faculty_endpoint):
    faculty_endpoint("provost", None)

    assert listed_ids(get_faculty.handle_get_faculty) == []


def test_reviews_show_a_faculty_member_only_their_own(reviews_endpoint):
    reviews_endpoint("faculty_member", 1)

    assert listed_ids(get_reviews.handle_get_reviews) == ["31"]


def test_reviews_show_a_fet_member_only_reviews_they_serve_on(reviews_endpoint):
    reviews_endpoint("fet_member", 7, served_ids={32})

    assert listed_ids(get_reviews.handle_get_reviews) == ["32"]


def test_reviews_show_an_admin_everything(reviews_endpoint):
    reviews_endpoint("admin", None)

    assert listed_ids(get_reviews.handle_get_reviews) == ["31", "32"]


def test_viewer_loads_the_office_record_only_for_chairs_and_deans(office_record):
    served = AsyncMock(return_value=set())

    asyncio.run(table_viewer.load_table_viewer(acting_as("faculty_member", 4)(None), served))
    dean = asyncio.run(table_viewer.load_table_viewer(acting_as("division_dean", 9)(None), served))

    office_record.assert_awaited_once_with(9)
    assert dean["division"] == "STEM"
    served.assert_not_awaited()


def test_viewer_loads_served_reviews_only_inside_the_fet_window(office_record):
    served = AsyncMock(return_value={5, 6})

    member = asyncio.run(table_viewer.load_table_viewer(acting_as("fet_member", 7)(None), served))
    admin_lead = asyncio.run(table_viewer.load_table_viewer(acting_as("fet_lead", 7, is_admin=True)(None), served))

    served.assert_awaited_once_with(7, "fet_member")
    assert member["servedIds"] == {"5", "6"}
    assert admin_lead["servedIds"] == set()
