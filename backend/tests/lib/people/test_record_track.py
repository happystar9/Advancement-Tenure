from datetime import date

from app.lib.people.faculty_record import built_fields, record_changes
from app.lib.people.faculty_record_access import saved_base_year

FACULTY = {
    "tenure_status": "On Track",
    "first_hire_date": date(2021, 8, 16),
}


def test_track_shows_the_tenure_status_from_the_faculty_row():
    assert built_fields(FACULTY, [])["track"] == "On Track"
    assert built_fields({**FACULTY, "tenure_status": None}, [])["track"] == ""


def test_track_edit_changes_the_tenure_status_column():
    changes, error = record_changes({"fields": {"track": "Tenured"}}, {"track": "On Track"})

    assert error is None
    assert changes is not None
    assert changes["faculty"] == {"tenure_status": "Tenured"}
    assert changes["upserts"] == {}


def test_unchanged_track_writes_nothing():
    changes, _error = record_changes({"fields": {"track": "On Track"}}, {"track": "On Track"})

    assert changes is not None
    assert changes["faculty"] == {}


def test_track_must_be_a_known_tenure_status():
    error = record_changes({"fields": {"track": "Adjunct"}}, {"track": ""})[1]

    assert error is not None
    assert error.startswith("track must be one of")


def test_eligibility_follows_a_track_being_saved():
    assert saved_base_year(FACULTY, {"fields": {"track": "Ineligible"}}) is None
    assert saved_base_year({**FACULTY, "tenure_status": "Ineligible"}, {"fields": {"track": "Tenured"}}) == 2027
    assert saved_base_year(FACULTY, {"fields": {"track": None}}) is None
    assert saved_base_year(FACULTY, {"fields": {"hired": "2019-08-19"}}) == 2025
