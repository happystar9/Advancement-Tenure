from app.lib.table.table_filters import apply_viewer_scope, table_viewer

REVIEW_ROWS = [
    {"id": "31", "facultyId": "1", "department": "English", "division": "Humanities", "isFetForward": False, "isAtForward": False},
    {"id": "32", "facultyId": "2", "department": "Biology", "division": "STEM", "isFetForward": True, "isAtForward": False},
    {"id": "33", "facultyId": "3", "department": "History", "division": "Humanities", "isFetForward": True, "isAtForward": True},
    {"id": "34", "facultyId": "1", "department": "English", "division": "Humanities", "isFetForward": True, "isAtForward": True},
]

FACULTY_ROWS = [
    {"id": "1", "department": "English", "division": "Humanities"},
    {"id": "2", "department": "Biology", "division": "STEM"},
    {"id": "3", "department": "History", "division": "Humanities"},
]


def viewer(role_name, faculty_id=None, faculty=None, served_ids=None, is_admin=False):
    acting = {"role_name": role_name, "faculty_id": faculty_id, "is_admin": is_admin}

    return table_viewer(acting, faculty, served_ids)


def review_ids(rows):
    return [row["id"] for row in rows]


def test_faculty_member_sees_only_their_own_reviews():
    visible = apply_viewer_scope(REVIEW_ROWS, viewer("faculty_member", 1), "facultyId")

    assert review_ids(visible) == ["31", "34"]


def test_faculty_member_sees_only_their_own_faculty_row():
    visible = apply_viewer_scope(FACULTY_ROWS, viewer("faculty_member", 2), "id")

    assert review_ids(visible) == ["2"]


def test_chair_sees_only_their_department():
    chair = viewer("department_chair", 9, {"department": "English", "division": "Humanities"})

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, chair, "facultyId")) == ["31", "34"]
    assert review_ids(apply_viewer_scope(FACULTY_ROWS, chair, "id")) == ["1"]


def test_dean_sees_only_their_division():
    dean = viewer("division_dean", 9, {"department": "History", "division": "Humanities"})

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, dean, "facultyId")) == ["31", "33", "34"]
    assert review_ids(apply_viewer_scope(FACULTY_ROWS, dean, "id")) == ["1", "3"]


def test_office_role_without_an_office_sees_nothing():
    chair = viewer("department_chair", 9, {"department": None, "division": None})

    assert apply_viewer_scope([{"id": "5", "facultyId": "5"}], chair, "facultyId") == []


def test_fet_lead_sees_only_reviews_they_serve_on():
    lead = viewer("fet_lead", 9, served_ids={"32"})

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, lead, "facultyId")) == ["32"]


def test_fet_member_sees_only_faculty_they_serve_on():
    member = viewer("fet_member", 9, served_ids={"3"})

    assert review_ids(apply_viewer_scope(FACULTY_ROWS, member, "id")) == ["3"]


def test_fet_member_outside_every_window_sees_nothing():
    member = viewer("fet_member", 9)

    assert apply_viewer_scope(REVIEW_ROWS, member, "facultyId") == []


def test_admin_in_their_own_fet_role_skips_the_window():
    lead = viewer("fet_lead", 9, is_admin=True)

    assert len(apply_viewer_scope(REVIEW_ROWS, lead, "facultyId")) == 4


def test_admin_sees_everything():
    admin = viewer("admin")

    assert len(apply_viewer_scope(REVIEW_ROWS, admin, "facultyId")) == 4
    assert len(apply_viewer_scope(FACULTY_ROWS, admin, "id")) == 3


def test_atc_sees_packets_the_fet_forwarded():
    atc = viewer("atc")

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, atc, "facultyId")) == ["32", "33", "34"]
    assert apply_viewer_scope(FACULTY_ROWS, atc, "id") == []


def test_provost_sees_packets_at_forwarded():
    provost = viewer("provost")

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, provost, "facultyId")) == ["33", "34"]
    assert apply_viewer_scope(FACULTY_ROWS, provost, "id") == []


def test_president_sees_packets_at_forwarded():
    president = viewer("president")

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, president, "facultyId")) == ["33", "34"]
    assert apply_viewer_scope(FACULTY_ROWS, president, "id") == []


def test_board_sees_packets_at_forwarded():
    board = viewer("board_of_trustees")

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, board, "facultyId")) == ["33", "34"]
    assert apply_viewer_scope(FACULTY_ROWS, board, "id") == []


def test_unknown_role_sees_only_its_own_rows():
    stranger = viewer("visiting_scholar", 3)

    assert review_ids(apply_viewer_scope(REVIEW_ROWS, stranger, "facultyId")) == ["33"]


def test_missing_viewer_sees_nothing():
    assert apply_viewer_scope(REVIEW_ROWS, None, "facultyId") == []
    assert apply_viewer_scope(REVIEW_ROWS, viewer(""), "facultyId") == []
