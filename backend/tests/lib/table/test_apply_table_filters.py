from app.lib.table.table_filters import apply_table_filters

rows = [
    {
        "id": "1",
        "name": "Ada Clark",
        "department": "English",
        "rank": "Associate",
        "year": "2026–27",
        "isNeedsAction": True,
    },
    {
        "id": "2",
        "name": "Ben Holt",
        "department": "Biology",
        "rank": "Assistant",
        "year": "2026–27",
        "isNeedsAction": False,
    },
    {
        "id": "3",
        "name": "Cara Reed",
        "department": "English",
        "rank": "Full",
        "year": "2025–26",
        "isNeedsAction": True,
    },
]

options = {
    "searchKeys": ["name", "department", "rank"],
    "selectKeys": ["department", "rank"],
}


def test_defaults_to_the_newest_year_and_keeps_needs_action_counts():
    result = apply_table_filters(rows, {}, options)

    assert result["year"] == "2026–27"
    assert result["allCount"] == 2
    assert result["needsActionCount"] == 1
    assert [row["id"] for row in result["rows"]] == ["1", "2"]


def test_filters_by_search_year_department_and_needs_action_scope():
    result = apply_table_filters(
        rows,
        {
            "year": "2026–27",
            "search": "clark",
            "department": "English",
            "scope": "needs-action",
        },
        options,
    )

    assert [row["id"] for row in result["rows"]] == ["1"]


def test_sorts_by_a_column():
    result = apply_table_filters(
        rows,
        {"year": "2026–27", "sort": "name", "dir": "desc"},
        options,
    )

    assert [row["name"] for row in result["rows"]] == ["Ben Holt", "Ada Clark"]


def test_can_return_every_year_when_all_years_is_set():
    result = apply_table_filters(rows, {"allYears": "true"}, options)

    assert result["year"] == ""
    assert result["allCount"] == 3
    assert [row["id"] for row in result["rows"]] == ["1", "2", "3"]


def test_finished_scope_keeps_teams_in_the_year_that_submitted_to_at():
    finished_rows = [
        {**rows[0], "isFinished": False},
        {**rows[1], "isFinished": True},
        {**rows[2], "isFinished": True},
    ]
    result = apply_table_filters(
        finished_rows,
        {"year": "2026–27", "scope": "finished"},
        options,
    )

    assert result["finishedCount"] == 1
    assert result["currentCount"] == 1
    assert [row["id"] for row in result["rows"]] == ["2"]


def test_current_scope_keeps_teams_in_the_year_that_have_not_submitted():
    team_rows = [
        {**rows[0], "isFinished": False},
        {**rows[1], "isFinished": True},
        {**rows[2], "isFinished": False},
    ]
    result = apply_table_filters(
        team_rows,
        {"year": "2026–27", "scope": "current"},
        options,
    )

    assert result["currentCount"] == 1
    assert [row["id"] for row in result["rows"]] == ["1"]


def test_returns_facet_options_from_the_full_set():
    result = apply_table_filters(rows, {"year": "2026–27"}, options)

    assert result["years"] == ["2026–27", "2025–26"]
    assert result["department"] == ["Biology", "English"]
    assert result["rank"] == ["Assistant", "Associate", "Full"]


def test_past_fet_filters_select_any_year_and_outcome_across_all_years():
    past = [
        {"id": "1", "year": "2026–27", "fetOutcome": "With A&T"},
        {"id": "2", "year": "2024–25", "fetOutcome": "Approved"},
        {"id": "3", "year": "2024–25", "fetOutcome": "With Board"},
    ]
    options = {"selectKeys": ["year", "fetOutcome"]}

    everything = apply_table_filters(past, {"allYears": "true"}, options)
    old_year = apply_table_filters(past, {"allYears": "true", "year": "2024–25"}, options)
    approved = apply_table_filters(past, {"allYears": "true", "fetOutcome": "Approved"}, options)

    assert [row["id"] for row in everything["rows"]] == ["1", "2", "3"]
    assert [row["id"] for row in old_year["rows"]] == ["2", "3"]
    assert [row["id"] for row in approved["rows"]] == ["2"]


def test_faculty_search_matches_badger_id():
    from app.handlers.table.get_faculty import FACULTY_FILTER

    faculty_rows = [
        {"id": "1", "name": "Ada Clark", "badgerId": "D00123456", "year": "2026–27"},
        {"id": "2", "name": "Ben Holt", "badgerId": "D00999999", "year": "2026–27"},
    ]

    result = apply_table_filters(faculty_rows, {"search": "d00123456"}, FACULTY_FILTER)

    assert [row["id"] for row in result["rows"]] == ["1"]


def test_faculty_track_group_filter_keeps_only_that_group():
    from app.handlers.table.get_faculty import FACULTY_FILTER

    faculty_rows = [
        {"id": "1", "name": "Ada Clark", "trackGroup": "tenure-track", "year": "2026–27"},
        {"id": "2", "name": "Ben Holt", "trackGroup": "non-tenure-track", "year": "2026–27"},
    ]

    tenure_track = apply_table_filters(faculty_rows, {"trackGroup": "tenure-track"}, FACULTY_FILTER)
    non_tenure_track = apply_table_filters(faculty_rows, {"trackGroup": "non-tenure-track"}, FACULTY_FILTER)
    everyone = apply_table_filters(faculty_rows, {}, FACULTY_FILTER)

    assert [row["id"] for row in tenure_track["rows"]] == ["1"]
    assert [row["id"] for row in non_tenure_track["rows"]] == ["2"]
    assert [row["id"] for row in everyone["rows"]] == ["1", "2"]

