from app.lib.table.table_filters import without_viewer

FACULTY_ROWS = [{"id": "4", "name": "Ada"}, {"id": "9", "name": "Ben"}]
REVIEW_ROWS = [{"id": "31", "facultyId": "4"}, {"id": "32", "facultyId": "9"}]


def test_leaves_out_the_viewer_from_faculty_rows():
    assert without_viewer(FACULTY_ROWS, 4, "id") == [{"id": "9", "name": "Ben"}]


def test_leaves_out_the_viewer_from_review_rows():
    assert without_viewer(REVIEW_ROWS, 9, "facultyId") == [{"id": "31", "facultyId": "4"}]


def test_keeps_every_row_without_a_viewer():
    assert without_viewer(FACULTY_ROWS, None, "id") == FACULTY_ROWS
