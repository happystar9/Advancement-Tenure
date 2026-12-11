from datetime import date

from app.repositories.fet_teams.fet_review_map import to_fet_team


def _review(**overrides):
    review = {
        "id": 12,
        "faculty_id": 7,
        "first_name": "Gregory",
        "last_name": "Wright",
        "badger_id": None,
        "department": "English",
        "division": "Humanities",
        "review_type": "tenure",
        "target_rank": None,
        "rank": "Assistant Professor",
        "date_due": None,
        "date_started": None,
        "created_at": None,
        "updated_at": None,
        "observation_count": 0,
        "chair_name": None,
        "has_letter": False,
        "letter_author": None,
        "has_all_agreed": False,
        "has_letter_sent": False,
        "lor_sent_at": None,
        "has_response": False,
        "at_forward": False,
        "fet_forward": False,
        "fet_forward_changed_at": None,
        "letter_due_extended_to": None,
        "response_due_extended_to": None,
        "packet_due_extended_to": None,
    }

    return {**review, **overrides}


def test_fet_team_reports_admin_due_extensions_by_deadline_key():
    team = to_fet_team(_review(letter_due_extended_to=date(2026, 12, 4), packet_due_extended_to="2026-12-18"), [])

    assert team["dueExtensions"] == {
        "letterDue": "2026-12-04",
        "responseDue": None,
        "packetDue": "2026-12-18",
    }


def test_fet_team_without_extensions_reports_none_for_each_step():
    team = to_fet_team(_review(), [])

    assert team["dueExtensions"] == {"letterDue": None, "responseDue": None, "packetDue": None}


def test_fet_team_without_admin_decisions_reports_nothing_recorded():
    team = to_fet_team(_review(), [])

    assert team["hasAtRecommendation"] is False
    assert team["isAtForward"] is False
    assert team["hasProvostDecision"] is False
    assert team["hasPresidentDecision"] is False


def test_fet_team_reports_admin_decisions_after_the_fet_packet():
    team = to_fet_team(
        _review(
            fet_forward=True,
            at_recommend=False,
            at_forward=True,
            provost_forward=True,
            provost_changed_at="2026-11-01T00:00:00Z",
            pres_approve=True,
        ),
        [],
    )

    assert team["hasAtRecommendation"] is True
    assert team["isAtRecommended"] is False
    assert team["isAtForward"] is True
    assert team["isProvostForward"] is True
    assert team["hasProvostDecision"] is True
    assert team["isPresApprove"] is True
    assert team["hasPresidentDecision"] is False


def test_fet_team_reports_whether_the_board_decides_and_what_it_decided():
    waiting = to_fet_team(_review(review_type="tenure", bot_approve=False), [])
    denied = to_fet_team(_review(review_type="tenure", bot_approve=False, bot_changed_at="2026-12-01T00:00:00Z"), [])
    interim = to_fet_team(_review(review_type="interim"), [])

    assert waiting["goesToBoard"] is True
    assert waiting["hasBoardDecision"] is False
    assert denied["hasBoardDecision"] is True
    assert denied["isBotApprove"] is False
    assert interim["goesToBoard"] is False


def test_fet_team_uses_the_admin_dossier_extension_as_the_dossier_due_date():
    team = to_fet_team(_review(due_extended_to=date(2027, 2, 5)), [])

    assert team["isDossierDueExtended"] is True
    assert team["deadlines"]["dossierDue"] == "2027-02-05"


def test_fet_team_without_a_dossier_extension_is_not_extended():
    team = to_fet_team(_review(), [])

    assert team["isDossierDueExtended"] is False


def test_fet_team_reports_overdue_deadlines_by_the_shared_rule():
    semesters = [{"starts_on": "2020-01-13", "ends_on": "2020-05-08"}]
    team = to_fet_team(_review(date_due=date(2020, 5, 1), has_letter_sent=True), [], semesters)

    assert team["isSettled"] is False
    assert team["isDueOverdue"] is True
    assert team["deadlineOverdue"]["letterDue"] is False
    assert team["deadlineOverdue"]["responseDue"] is True
    assert team["deadlineOverdue"]["packetDue"] is True


def test_a_forwarded_or_ended_team_has_nothing_overdue():
    forwarded = to_fet_team(_review(date_due=date(2020, 5, 1), fet_forward=True), [])
    ended = to_fet_team(_review(date_due=date(2020, 5, 1), ended_early_at="2020-04-01"), [])

    assert forwarded["isDueOverdue"] is False
    assert ended["isSettled"] is True
    assert not any(ended["deadlineOverdue"].values())
