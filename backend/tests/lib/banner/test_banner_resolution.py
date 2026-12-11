import pytest

from app.lib.banner.banner_conflicts import (
    choice_error,
    parse_resolve_body,
    resolution_for,
)


def conflict(kind="field", status="open", resolution=None):
    return {"kind": kind, "status": status, "resolution": resolution}


def test_parses_ids_and_choice():
    assert parse_resolve_body({"ids": [3, 4, 3], "choice": "use_banner"}) == ([3, 4], "use_banner", None)


@pytest.mark.parametrize("body", [
    None,
    {"ids": [], "choice": "use_banner"},
    {"ids": ["3"], "choice": "use_banner"},
    {"ids": [True], "choice": "use_banner"},
    {"ids": [3], "choice": "delete"},
    {"ids": list(range(1, 502)), "choice": "add"},
])
def test_rejects_bad_bodies(body):
    assert parse_resolve_body(body)[2] is not None


@pytest.mark.parametrize("kind,choice", [
    ("field", "use_banner"),
    ("field", "keep_ours"),
    ("office", "keep_ours"),
    ("new_person", "add"),
    ("new_person", "ignore"),
    ("email_collision", "same_person"),
    ("email_collision", "ignore"),
    ("departed", "mark_left"),
    ("departed", "keep_ours"),
    ("returned", "mark_returned"),
    ("returned", "keep_ours"),
])
def test_allows_choices_that_fit_the_kind(kind, choice):
    assert choice_error(conflict(kind), choice) is None


@pytest.mark.parametrize("kind,choice", [
    ("field", "add"),
    ("new_person", "use_banner"),
    ("email_collision", "add"),
    ("office", "ignore"),
    ("departed", "ignore"),
    ("departed", "mark_returned"),
    ("returned", "mark_left"),
    ("field", "mark_left"),
])
def test_rejects_choices_for_another_kind(kind, choice):
    assert choice_error(conflict(kind), choice) is not None


def test_resolved_conflicts_cannot_be_resolved_again():
    assert choice_error(conflict(status="resolved", resolution="keep_ours"), "use_banner") is not None


def test_only_ignored_people_can_be_restored():
    assert choice_error(conflict("new_person", "resolved", "ignored"), "restore") is None
    assert choice_error(conflict("new_person"), "restore") is not None


def test_ignore_is_stored_as_ignored():
    assert resolution_for("ignore") == "ignored"
    assert resolution_for("keep_ours") == "keep_ours"
