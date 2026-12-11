from app.lib.table.table_status import needs_annual_evaluation


def test_preparing_review_without_an_annual_evaluation_needs_one():
    assert needs_annual_evaluation({"hasAnnualEvaluation": False}) is True


def test_review_with_an_annual_evaluation_does_not_need_one():
    assert needs_annual_evaluation({"hasAnnualEvaluation": True}) is False


def test_finished_review_does_not_need_one():
    assert needs_annual_evaluation({"hasAnnualEvaluation": False, "isFetForward": True}) is False
