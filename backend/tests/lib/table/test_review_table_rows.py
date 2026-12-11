from app.lib.table.table_rows import to_review_table_row
from app.lib.table.table_status import faculty_track


def test_to_review_table_row_defaults_current_step_to_at_when_the_fet_tag_is_off():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "Jane",
        "lastName": "Barlow",
        "department": "Mathematics",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-09-17",
        "fetLeadName": "Pat Holt",
        "observationCount": 0,
    }

    assert to_review_table_row(review).get("currentStep") == "A&T"


def test_to_review_table_row_uses_fet_step_when_the_has_fet_tag_is_on():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "Jane",
        "lastName": "Barlow",
        "department": "Mathematics",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-09-17",
        "fetLeadName": "Pat Holt",
        "observationCount": 0,
    }

    assert to_review_table_row(review, has_fet=True).get("currentStep") == "Course observations"
    assert (
        to_review_table_row({**review, "observationCount": 2}, has_fet=True).get("currentStep")
        == "Comprehensive review (Form D)"
    )
    assert to_review_table_row({**review, "observationCount": 2}, has_fet=True).get("observationCount") == 2
    assert to_review_table_row({**review, "letterSentAt": "2026-09-01"}, has_fet=True).get("hasLetterSent") is True
    assert to_review_table_row({**review, "hasResponse": True}, has_fet=True).get("hasResponse") is True


def test_to_review_table_row_keeps_later_pipeline_steps_even_with_the_fet_tag():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "Jane",
        "lastName": "Barlow",
        "department": "Mathematics",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-09-17",
        "fetLeadName": "Pat Holt",
        "observationCount": 0,
    }

    assert (
        to_review_table_row({**review, "isProvostForward": True}, has_fet=True).get("currentStep")
        == "President"
    )


def test_to_review_table_row_names_the_packet_when_earlier_fet_work_is_done():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "David",
        "lastName": "Clark",
        "department": "Mathematics",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2027-05-09",
        "observationCount": 3,
        "hasComprehensiveReview": True,
        "hasFetLetter": True,
        "allFetMembersAgreed": True,
        "hasResponse": True,
    }

    assert to_review_table_row(review, has_fet=True).get("currentStep") == "Final FET packet"
    assert (
        to_review_table_row({**review, "isFetForward": True}, has_fet=True).get("currentStep")
        == "A&T committee"
    )


def test_to_review_table_row_marks_finished_when_the_packet_reached_at():
    review = {
        "id": 6,
        "facultyId": 12,
        "firstName": "Ada",
        "lastName": "Clark",
        "department": "English",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-11-15",
    }

    assert to_review_table_row(review).get("isFinished") is False
    assert to_review_table_row({**review, "isFetForward": True}).get("isFinished") is True
    assert to_review_table_row({**review, "isAtForward": True}).get("isFinished") is False


def test_to_review_table_row_marks_a_final_decision_once_the_board_or_president_decides():
    review = {"id": 7, "facultyId": 13, "reviewType": "advancement", "isFetForward": True, "isAtForward": True}

    assert to_review_table_row(review).get("hasFinalDecision") is False
    assert to_review_table_row({**review, "isPresApprove": True}).get("hasFinalDecision") is False
    assert to_review_table_row({**review, "isPresApprove": True, "isBotApprove": True}).get("hasFinalDecision") is True
    assert to_review_table_row({**review, "reviewType": "interim", "isPresApprove": True}).get("hasFinalDecision") is True


def test_to_review_table_row_names_the_advancement_target_rank():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "Jane",
        "lastName": "Barlow",
        "rank": "Assistant Professor",
        "department": "Mathematics",
        "reviewType": "advancement_+_tenure",
        "targetRank": "Associate Professor",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-09-17",
    }

    row = to_review_table_row(review)

    assert row.get("reviewType") == "Advancement + Tenure"
    assert row.get("reviewTypeLabel") == "Advancement to Associate Professor + Tenure"
    assert row.get("targetRank") == "Associate Professor"


def test_to_review_table_row_carries_track_and_fet_outcome():
    review = {"id": 8, "facultyId": 2, "reviewType": "tenure", "tenureStatus": "tenure-track"}

    assert to_review_table_row(review)["fetOutcome"] == "With A&T"
    assert to_review_table_row({**review, "isAtForward": True})["fetOutcome"] == "With Provost"
    assert to_review_table_row({**review, "isAtForward": True, "isProvostForward": False, "provostChangedAt": "2026-11-17"})["fetOutcome"] == "With President"
    assert to_review_table_row({**review, "isAtForward": True, "isPresApprove": False, "presChangedAt": "2026-11-20"})["fetOutcome"] == "Not approved"
    assert to_review_table_row({**review, "isPresApprove": True, "botChangedAt": "2026-12-01"})["fetOutcome"] == "Not approved"
    assert to_review_table_row({**review, "isPresApprove": True})["fetOutcome"] == "With Board"
    assert to_review_table_row({**review, "isBotApprove": True})["fetOutcome"] == "Approved"
    assert to_review_table_row(review)["track"] == faculty_track("tenure-track")


def test_fet_packet_due_comes_from_the_calendar_not_the_old_review_due():
    review = {
        "id": 8,
        "facultyId": 2,
        "reviewType": "advancement",
        "dateDue": "2026-09-17",
        "dueExtendedTo": "2026-09-30",
        "deadlines": {"packetDue": "2026-12-04"},
    }

    assert to_review_table_row(review, has_fet=True)["fetPacketDue"] == "2026-12-04"


def test_to_review_table_row_passes_the_faculty_photo_through():
    review = {"id": 8, "facultyId": 2, "reviewType": "tenure", "photoUrl": "https://idphotos.snow.edu/B1.jpg"}

    assert to_review_table_row(review)["photoUrl"] == "https://idphotos.snow.edu/B1.jpg"
    assert to_review_table_row({"id": 8, "facultyId": 2})["photoUrl"] is None


def test_to_review_table_row_flags_whether_a_t_uploaded_a_letter():
    review = {
        "id": 8,
        "facultyId": 2,
        "firstName": "Jane",
        "lastName": "Barlow",
        "department": "Mathematics",
        "reviewType": "advancement",
        "dateStarted": "2026-09-08",
        "dateDue": "2026-09-17",
        "fetLeadName": "Pat Holt",
        "observationCount": 0,
    }

    assert to_review_table_row(review).get("hasAtLetter") is False
    assert to_review_table_row({**review, "hasAtLetter": True}).get("hasAtLetter") is True
