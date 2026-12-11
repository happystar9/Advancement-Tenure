from app.lib.table.table_status import needs_aa_approval


def test_pending_dossier_needs_approval_without_a_fet():
    assert needs_aa_approval({"aaStatus": "pending"}) is True


def test_pending_dossier_needs_approval_with_a_fet():
    assert needs_aa_approval({"aaStatus": "pending", "fetLeadName": "Lee Park"}) is True


def test_approved_dossier_stays_until_a_fet_exists():
    assert needs_aa_approval({"aaStatus": "approved"}) is True


def test_approved_dossier_leaves_once_a_fet_exists():
    assert needs_aa_approval({"aaStatus": "approved", "fetTeamNames": "Lee Park"}) is False


def test_returned_dossier_does_not_need_approval():
    assert needs_aa_approval({"aaStatus": "returned"}) is False


def test_finished_review_does_not_need_approval():
    assert needs_aa_approval({"aaStatus": "approved", "isFetForward": True}) is False
