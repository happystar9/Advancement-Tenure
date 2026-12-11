from app.lib.table.table_format import mou_file_fields, without_mou_files
from app.lib.table.table_rows import to_faculty_table_row, to_review_table_row
from app.repositories.people.faculty_sql import FACULTY_SQL
from app.repositories.table.mou_files_sql import mou_files_lateral_sql
from app.repositories.table.review_repository import REVIEW_SQL

NEWEST = {"id": 12, "name": "MOU_Warren_2026.pdf", "uploadedAt": "2026-10-03T15:00:00+00:00"}
OLDER = {"id": 9, "name": "LOA_Warren_course.pdf", "uploadedAt": "2026-08-21T15:00:00+00:00"}

REVIEW = {
    "id": 8,
    "facultyId": 2,
    "firstName": "Patricia",
    "lastName": "Warren",
    "reviewType": "tenure",
    "dateStarted": "2026-09-08",
    "dateDue": "2027-01-15",
    "observationCount": 0,
}


def test_the_newest_file_dates_the_row_and_every_file_is_counted():
    fields = mou_file_fields([NEWEST, OLDER])

    assert fields == {"mouFileCount": 2, "mouUploadedAt": "2026-10-03T15:00:00+00:00"}


def test_no_files_leaves_a_blank_date_so_needed_rows_sort_first():
    assert mou_file_fields(None) == {"mouFileCount": 0, "mouUploadedAt": ""}


def test_without_mou_files_drops_the_upload_details_but_keeps_has_mou():
    rows = without_mou_files([{"id": "1", "hasMou": True, **mou_file_fields([NEWEST])}])

    assert rows == [{"id": "1", "hasMou": True}]


def test_review_and_faculty_rows_carry_their_mou_upload_details():
    review_row = to_review_table_row({**REVIEW, "hasMou": True, "mouFiles": [NEWEST, OLDER]})
    faculty_row = to_faculty_table_row({"id": 2, "firstName": "Patricia", "lastName": "Warren", "mouFiles": [NEWEST]})

    assert review_row["mouFileCount"] == 2
    assert review_row["mouUploadedAt"] == "2026-10-03T15:00:00+00:00"
    assert faculty_row["mouFileCount"] == 1


def test_mou_files_come_from_the_current_dossier_first():
    sql = mou_files_lateral_sql("d")

    assert "dd_mou.dossier_id = d.id" in sql
    assert "mou_category.label = 'MOUs/LOAs'" in sql
    assert "mou.is_sample = FALSE" in sql


def test_mou_files_fall_back_to_the_last_submitted_dossier_only_when_the_current_one_has_none():
    sql = mou_files_lateral_sql("d")

    assert "prev_dossier.submitted_at IS NOT NULL" in sql
    assert "(prev_dossier.created_date, prev_dossier.id) < (d.created_date, d.id)" in sql
    assert "ORDER BY prev_dossier.created_date DESC, prev_dossier.id DESC" in sql
    assert "AND NOT EXISTS (" in sql


def test_mou_files_list_newest_upload_first():
    assert "ORDER BY mou_file.created_at DESC, mou_file.id DESC" in mou_files_lateral_sql("d")


def test_has_mou_follows_the_same_rule_as_the_file_list():
    assert mou_files_lateral_sql("d") in REVIEW_SQL
    assert "json_array_length(mou_files.files) > 0 AS has_mou" in REVIEW_SQL


def test_faculty_rows_use_their_newest_dossier_for_mou_files():
    assert mou_files_lateral_sql("current_dossier") in FACULTY_SQL
    assert "ORDER BY d.created_date DESC, d.id DESC" in FACULTY_SQL
