import pytest

from app.lib.banner.banner_conflicts import conflict_view
from app.lib.banner.faculty_overrides import parse_track_body, parse_track_overrides


def test_parse_accepts_a_known_track():
    assert parse_track_body({"facultyId": 4, "tenureStatus": " On Track "}) == (
        {"faculty_id": 4, "tenure_status": "On Track"},
        None,
    )


@pytest.mark.parametrize("body", [{"tenureStatus": "Tenured"}, {"facultyId": "4"}, {"facultyId": True}, None])
def test_parse_needs_a_faculty_id(body):
    assert parse_track_body(body)[1] == "Send a facultyId"


@pytest.mark.parametrize("value", [None, "", "Adjunct", "tenured"])
def test_parse_rejects_an_unknown_or_blank_track(value):
    error = parse_track_body({"facultyId": 4, "tenureStatus": value})[1]

    assert error is not None
    assert error.startswith("Track must be one of")


def test_conflict_view_carries_the_current_track():
    row = {"id": 1, "kind": "field", "banner_id": "900100", "faculty_id": 4, "field": "rank"}

    assert conflict_view({**row, "tenure_status": "Tenured"})["tenureStatus"] == "Tenured"
    assert conflict_view(row)["tenureStatus"] == ""


def test_track_overrides_map_conflict_ids_to_tracks():
    assert parse_track_overrides({"tracks": {"4": " Tenured ", "7": "Ineligible"}}) == (
        {4: "Tenured", 7: "Ineligible"},
        None,
    )
    assert parse_track_overrides({}) == ({}, None)


@pytest.mark.parametrize("tracks", [["Tenured"], {"four": "Tenured"}, {"4": "Adjunct"}, {"4": ""}])
def test_track_overrides_reject_bad_values(tracks):
    overrides, error = parse_track_overrides({"tracks": tracks})

    assert overrides is None
    assert error is not None
