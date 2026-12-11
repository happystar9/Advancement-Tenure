from datetime import date, datetime, timezone

from app.lib.banner.banner_sync_plan import departure_kind, plan_sync

SEEN_AT = datetime(2026, 11, 1, 12, tzinfo=timezone.utc)
BEFORE = datetime(2026, 10, 1, 12, tzinfo=timezone.utc)
AFTER = datetime(2026, 11, 15, 12, tzinfo=timezone.utc)


def faculty_row(**overrides):
    return {
        "id": 7,
        "banner_id": "900100",
        "email": "ada.lovelace@snow.edu",
        "left_on": None,
        "banner_synced_at": SEEN_AT,
        **overrides,
    }


def known(rows, decisions=None):
    return {
        "faculty_by_banner_id": {row["banner_id"]: row for row in rows},
        "faculty_id_by_email": {row["email"]: row["id"] for row in rows},
        "offices_by_faculty": {},
        "acknowledged_by_faculty": {},
        "ignored_banner_ids": set(),
        "departure_decisions": decisions or {},
    }


def test_someone_missing_from_a_pull_has_departed():
    row = faculty_row()

    assert departure_kind(row, {"900200"}, known([row])) == "departed"


def test_someone_still_in_the_pull_has_not_departed():
    row = faculty_row()

    assert departure_kind(row, {"900100"}, known([row])) is None


def test_a_record_banner_never_matched_is_left_alone():
    row = faculty_row(banner_synced_at=None)

    assert departure_kind(row, {"900200"}, known([row])) is None


def test_still_here_holds_until_banner_sends_them_again():
    row = faculty_row()
    kept_after = known([row], {7: {("departed", "keep_ours"): AFTER}})
    kept_before = known([row], {7: {("departed", "keep_ours"): BEFORE}})

    assert departure_kind(row, {"900200"}, kept_after) is None
    assert departure_kind(row, {"900200"}, kept_before) == "departed"


def test_someone_marked_as_left_who_is_back_has_returned():
    row = faculty_row(left_on=date(2026, 11, 2))

    assert departure_kind(row, {"900100"}, known([row])) == "returned"
    assert departure_kind(row, {"900200"}, known([row])) is None


def test_keep_as_left_holds_until_they_are_marked_as_left_again():
    row = faculty_row(left_on=date(2026, 11, 2))
    kept = known([row], {7: {("departed", "mark_left"): SEEN_AT, ("returned", "keep_ours"): AFTER}})
    left_again = known([row], {7: {("departed", "mark_left"): AFTER, ("returned", "keep_ours"): SEEN_AT}})

    assert departure_kind(row, {"900100"}, kept) is None
    assert departure_kind(row, {"900100"}, left_again) == "returned"


def test_a_full_pull_opens_a_departed_conflict_and_counts_it():
    row = faculty_row()

    plan = plan_sync([], known([row]), pulled_ids={"900200"})

    assert plan["counts"]["departed"] == 1
    assert plan["conflicts"] == [{
        "kind": "departed",
        "banner_id": "900100",
        "faculty_id": 7,
        "field": "",
        "our_value": None,
        "banner_value": None,
        "banner_row": None,
    }]


def test_an_empty_pull_flags_nobody():
    plan = plan_sync([], known([faculty_row()]), pulled_ids=set())

    assert plan["conflicts"] == []
    assert plan["counts"]["departed"] == 0


def test_staging_one_person_never_checks_departures():
    plan = plan_sync([], known([faculty_row()]))

    assert plan["conflicts"] == []
