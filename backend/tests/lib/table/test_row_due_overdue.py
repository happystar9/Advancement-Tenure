from datetime import date

from app.lib.table.table_rows import to_review_table_row

TODAY = date(2026, 12, 2)
ROW = {"id": 3, "facultyId": 8, "reviewType": "tenure", "dateDue": "2026-12-01", "dossierDue": "2026-09-04"}


def test_the_due_column_and_dossier_due_carry_overdue_flags():
    row = to_review_table_row(ROW, today=TODAY)

    assert row["isDueOverdue"] is True
    assert row["isDossierOverdue"] is True


def test_a_dossier_with_academic_affairs_is_not_overdue_but_a_returned_one_is():
    assert to_review_table_row({**ROW, "aaStatus": "pending"}, today=TODAY)["isDossierOverdue"] is False
    assert to_review_table_row({**ROW, "dossierSubmittedAt": "2026-09-01"}, today=TODAY)["isDossierOverdue"] is False
    assert to_review_table_row(
        {**ROW, "aaStatus": "returned", "dossierSubmittedAt": "2026-09-01"}, today=TODAY,
    )["isDossierOverdue"] is True


def test_letter_response_rows_use_the_response_due_date():
    sent = {**ROW, "dateDue": "2027-04-01", "letterSentAt": "2026-11-01T18:00:00Z"}

    assert to_review_table_row(sent, is_letter_response=True, today=TODAY)["isDueOverdue"] is True
    assert to_review_table_row(
        {**sent, "isFetForward": True}, is_letter_response=True, today=TODAY,
    )["isDueOverdue"] is False


def test_a_settled_review_has_no_overdue_dates():
    row = to_review_table_row({**ROW, "endedEarlyAt": "2026-11-01"}, today=TODAY)

    assert row["isDueOverdue"] is False
    assert row["isDossierOverdue"] is False
