from datetime import date

from app.lib.banner.banner_sync_plan import (
    banner_values,
    office_values_by_faculty,
    person_from_stored_row,
    plan_sync,
    should_flag,
    stored_banner_row,
)


def person(**overrides):
    return {
        "banner_id": "900100",
        "badger_id": "900100",
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada.lovelace@snow.edu",
        "department_code": "MATH",
        "department": "Mathematics",
        "division": "Natural Sciences",
        "rank": "Assistant Professor",
        "tenure_status": "On Track",
        "first_hire_date": date(2019, 8, 19),
        "rank_started_on": date(2021, 8, 18),
        "tenure_awarded_on": None,
        "offices": set(),
        **overrides,
    }


def faculty_row(**overrides):
    row = {key: value for key, value in person().items() if key not in ("offices", "department_code", "badger_id")}

    return {"id": 7, **row, **overrides}


def known(rows=(), offices=None, acknowledged=None, ignored=()):
    return {
        "faculty_by_banner_id": {row["banner_id"]: row for row in rows},
        "faculty_id_by_email": {row["email"].lower(): row["id"] for row in rows},
        "offices_by_faculty": offices or {},
        "acknowledged_by_faculty": acknowledged or {},
        "ignored_banner_ids": set(ignored),
    }


def flagged_fields(plan):
    return sorted(conflict["field"] for conflict in plan["conflicts"])


def test_flags_a_difference_nobody_decided_on():
    assert should_flag("History", "English", None)


def test_does_not_flag_matching_values():
    assert not should_flag("English", "English", None)


def test_a_decision_holds_while_banner_sends_the_same_value():
    assert not should_flag("History", "English", "English")


def test_a_new_banner_value_flags_again():
    assert should_flag("History", "Spanish", "English")


def test_unchanged_person_has_no_conflicts():
    plan = plan_sync([person()], known([faculty_row()]))

    assert plan["conflicts"] == []
    assert plan["counts"]["matched"] == 1
    assert plan["counts"]["unchanged"] == 1
    assert plan["matched_ids"] == [7]
    assert plan["job_titles"] == [None]


def test_matched_people_carry_their_job_title():
    plan = plan_sync([person(job_title="Associate Professor, Dean")], known([faculty_row()]))

    assert plan["job_titles"] == ["Associate Professor, Dean"]
    assert plan["conflicts"] == []


def test_new_people_keep_their_job_title_for_add():
    plan = plan_sync([person(job_title="Professor, Dean")], known())

    assert plan["conflicts"][0]["banner_row"]["job_title"] == "Professor, Dean"


def test_every_difference_is_flagged_and_values_compare_as_text():
    row = faculty_row(rank="Instructor", first_hire_date=date(2018, 8, 20), email="Ada.Lovelace@snow.edu")
    plan = plan_sync([person()], known([row]))

    assert flagged_fields(plan) == ["first_hire_date", "rank"]
    start_date = next(c for c in plan["conflicts"] if c["field"] == "first_hire_date")
    assert start_date["our_value"] == "2018-08-20"
    assert start_date["banner_value"] == "2019-08-19"
    assert start_date["kind"] == "field"


def test_acknowledged_values_are_not_flagged_again():
    row = faculty_row(rank="Instructor")
    plan = plan_sync([person()], known([row], acknowledged={7: {"rank": "Assistant Professor"}}))

    assert plan["conflicts"] == []


def test_every_pull_records_the_last_banner_value():
    plan = plan_sync([person()], known([faculty_row()]))

    assert (7, "first_hire_date", "2019-08-19") in plan["sync_rows"]
    assert (7, "department_chair", "") in plan["sync_rows"]


def test_office_changes_are_office_conflicts():
    chair = person(offices={"department_chair"})
    plan = plan_sync([chair], known([faculty_row()], offices={7: {"division_dean": "Arts"}}))

    offices = {c["field"]: c for c in plan["conflicts"]}
    assert offices["department_chair"]["kind"] == "office"
    assert offices["department_chair"]["banner_value"] == "Mathematics"
    assert offices["division_dean"]["our_value"] == "Arts"
    assert offices["division_dean"]["banner_value"] == ""


def test_new_banner_person_waits_for_review():
    plan = plan_sync([person()], known())

    assert plan["counts"]["newPeople"] == 1
    conflict = plan["conflicts"][0]
    assert conflict["kind"] == "new_person"
    assert conflict["faculty_id"] is None
    assert conflict["banner_row"]["first_hire_date"] == "2019-08-19"


def test_email_owned_by_another_row_is_a_collision():
    seed = faculty_row(id=3, banner_id="SEED-0003", email="ADA.LOVELACE@snow.edu")
    plan = plan_sync([person()], known([seed]))

    conflict = plan["conflicts"][0]
    assert conflict["kind"] == "email_collision"
    assert conflict["faculty_id"] == 3
    assert plan["counts"]["emailCollisions"] == 1


def test_ignored_people_stay_ignored():
    plan = plan_sync([person()], known(ignored={"900100"}))

    assert plan["conflicts"] == []
    assert plan["counts"]["ignored"] == 1


def test_a_banner_id_listed_twice_is_planned_once():
    plan = plan_sync([person(), person()], known())

    assert len(plan["conflicts"]) == 1


def test_office_skips_are_counted():
    plan = plan_sync([person(offices={"department_chair"}, department=None)], known())

    assert plan["office_skipped"] == {"Chair has no department": 1}


def test_offices_group_by_person():
    rows = [
        {"faculty_id": 1, "office": "department_chair", "department": "Math", "division": "Sci"},
        {"faculty_id": 1, "office": "department_chair", "department": "Art", "division": "Arts"},
        {"faculty_id": 2, "office": "division_dean", "department": None, "division": "Sci"},
    ]

    assert office_values_by_faculty(rows) == {
        1: {"department_chair": "Art; Math", "division_dean": ""},
        2: {"department_chair": "", "division_dean": "Sci"},
    }


def test_stored_rows_round_trip_offices():
    row = stored_banner_row(person(offices={"division_dean"}))

    assert row["offices"] == ["division_dean"]
    assert banner_values(person_from_stored_row(row))["division_dean"] == "Natural Sciences"
