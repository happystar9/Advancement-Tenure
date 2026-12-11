from app.lib.table.table_rows import to_review_table_row
from app.lib.table.table_status import admin_stage, needs_forwarding, needs_mou

REVIEW = {
    "id": 8,
    "facultyId": 2,
    "firstName": "Jane",
    "lastName": "Barlow",
    "reviewType": "advancement",
    "dateStarted": "2026-09-08",
    "dateDue": "2026-09-17",
}

WITH_TEAM = {**REVIEW, "fetLeadName": "Pat Holt"}


def test_admin_stage_flags_fet_reviews_without_a_team():
    assert admin_stage(REVIEW) == "needs-fet"


def test_admin_stage_is_preparing_until_the_dossier_is_submitted():
    assert admin_stage(WITH_TEAM) == "preparing"


def test_admin_stage_holds_dossiers_waiting_for_academic_affairs():
    submitted = {**WITH_TEAM, "dossierSubmittedAt": "2026-09-10T12:00:00Z"}

    assert admin_stage({**submitted, "aaStatus": "pending"}) == "submitted"
    assert admin_stage({**submitted, "aaStatus": "approved"}) == ""


def test_admin_stage_returned_dossiers_go_back_to_preparing():
    assert admin_stage({**WITH_TEAM, "aaStatus": "returned"}) == "preparing"


def test_admin_stage_is_blank_once_the_review_leaves_fet():
    assert admin_stage({**REVIEW, "isFetForward": True}) == ""
    assert admin_stage({**WITH_TEAM, "isAtForward": True}) == ""


def test_to_review_table_row_includes_the_admin_stage():
    assert to_review_table_row(REVIEW).get("adminStage") == "needs-fet"


def test_needs_mou_while_the_review_is_before_the_fet_without_one():
    assert needs_mou(REVIEW) is True
    assert needs_mou({**WITH_TEAM, "aaStatus": "pending", "dossierSubmittedAt": "2026-09-10T12:00:00Z"}) is True


def test_needs_mou_is_false_once_an_mou_is_attached():
    assert needs_mou({**REVIEW, "hasMou": True}) is False


def test_needs_mou_is_false_after_the_review_leaves_fet():
    assert needs_mou({**REVIEW, "isFetForward": True}) is False


def test_review_row_reports_mou_status():
    row = to_review_table_row({**WITH_TEAM, "hasMou": True})

    assert row.get("hasMou") is True
    assert row.get("isNeedsMou") is False


def test_needs_forwarding_once_the_fet_sends_its_packet_and_before_it_is_sent_on():
    assert needs_forwarding({**WITH_TEAM, "isFetForward": True}) is True
    assert needs_forwarding({**WITH_TEAM, "isFetForward": True, "atRecommend": True}) is True


def test_does_not_need_forwarding_before_the_fet_packet_or_once_sent():
    assert needs_forwarding(WITH_TEAM) is False
    assert needs_forwarding({**WITH_TEAM, "isFetForward": True, "isAtForward": True}) is False


def test_review_rows_carry_the_forwarding_flag():
    row = to_review_table_row({**WITH_TEAM, "isFetForward": True})

    assert row["isNeedsForwarding"] is True


def test_review_row_labels_its_action_plan_status_for_the_filter():
    assert to_review_table_row({**WITH_TEAM, "hasActionPlan": True})["actionPlanStatus"] == "On file"
    assert to_review_table_row(WITH_TEAM)["actionPlanStatus"] == "None"
