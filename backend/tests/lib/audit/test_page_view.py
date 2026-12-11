from app.lib.audit.page_view import (
    format_role_name,
    normalize_page_path,
    page_view_entry,
    page_view_kind,
)


def test_normalize_page_path_keeps_a_rooted_path_and_rejects_other_values():
    assert normalize_page_path("/role/admin?staffId=3") == "/role/admin?staffId=3"
    assert normalize_page_path("  /login  ") == "/login"
    assert normalize_page_path("role/admin") == ""
    assert normalize_page_path("") == ""


def test_page_view_kind_keeps_login_and_tab_and_treats_other_values_as_navigation():
    assert page_view_kind("login") == "login"
    assert page_view_kind("tab") == "tab"
    assert page_view_kind("navigation") == "navigation"
    assert page_view_kind("") == "navigation"


def test_page_view_entry_describes_a_sign_in_with_the_acting_role():
    actor = {"personName": "Jane Ashby", "roleName": "faculty_member"}
    entry = page_view_entry("login", "/role/faculty_member?facultyId=78")

    assert entry["action"] == "view"
    assert entry["tableName"] == "login"
    assert entry["summary"](actor) == "Jane Ashby signed in as Faculty Member."
    assert entry["details"] == {
        "kind": "login",
        "path": "/role/faculty_member?facultyId=78",
    }


def test_page_view_entry_describes_a_page_open_with_the_path():
    actor = {"personName": "Jane Ashby", "roleName": "faculty_member"}
    entry = page_view_entry("navigation", "/role/admin?staffId=3")

    assert entry["tableName"] == "page"
    assert entry["summary"](actor) == "Jane Ashby opened /role/admin?staffId=3."


def test_page_view_entry_describes_a_table_tab_with_the_section_title():
    actor = {"personName": "Jane Ashby", "roleName": "faculty_member"}
    entry = page_view_entry("tab", "/role/admin?staffId=3", "Currently in review")

    assert entry["tableName"] == "page"
    assert entry["summary"](actor) == "Jane Ashby opened Currently in review."
    assert entry["details"] == {
        "kind": "tab",
        "path": "/role/admin?staffId=3",
        "tab": "Currently in review",
    }


def test_format_role_name_title_cases_a_role_name():
    assert format_role_name("board_of_trustees") == "Board Of Trustees"
    assert format_role_name("") == ""
