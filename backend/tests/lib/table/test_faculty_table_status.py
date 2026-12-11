from app.lib.table.table_status import is_adjunct, is_non_faculty, without_adjuncts, without_non_faculty


def test_is_adjunct_matches_only_the_adjunct_employees_class():
    assert is_adjunct("Adjunct Employees")
    assert is_adjunct("  adjunct employees ")
    assert not is_adjunct("Full-time Faculty")
    assert not is_adjunct("Adjunct Faculty")
    assert not is_adjunct("Out of State Adjunct Employees")
    assert not is_adjunct(None)
    assert not is_adjunct("")


def test_without_adjuncts_keeps_everyone_but_adjunct_employees():
    faculty = [
        {"id": 1, "employeeClass": "Adjunct Employees"},
        {"id": 2, "employeeClass": "Full-time Faculty"},
        {"id": 3, "employeeClass": None},
        {"id": 4},
    ]

    assert [person["id"] for person in without_adjuncts(faculty)] == [2, 3, 4]


def test_is_non_faculty_matches_coaches_and_permanent_part_time_hourly():
    assert is_non_faculty("Coaches")
    assert is_non_faculty("  Assistant Coach ")
    assert is_non_faculty("Permanent Part-time Hourly")
    assert is_non_faculty("permanent part-time hourly ")
    assert is_non_faculty("Permanent Part Time Hourly")
    assert is_non_faculty("Part-time Coaching")
    assert is_non_faculty("Part Time Coaching")
    assert is_non_faculty("Full-Tiime Non-Exempt")
    assert is_non_faculty("Full-Time Non-Exempt")
    assert is_non_faculty("full time non exempt")
    assert not is_non_faculty("Full-Time Exempt")
    assert is_non_faculty("Short-Term Part-Time")
    assert is_non_faculty("short term part time")
    assert not is_non_faculty("Full-time Faculty")
    assert not is_non_faculty("Adjunct Employees")
    assert not is_non_faculty(None)


def test_without_non_faculty_keeps_faculty_and_blank_classes():
    faculty = [
        {"id": 1, "employeeClass": "Coaches"},
        {"id": 2, "employeeClass": "Full-time Faculty"},
        {"id": 3, "employeeClass": "Permanent Part-time Hourly"},
        {"id": 4, "employeeClass": None},
    ]

    assert [person["id"] for person in without_non_faculty(faculty)] == [2, 4]
