from app.lib.fet_teams.admin_progress import admin_progress_steps


def by_id(team):
    return {step["id"]: step for step in admin_progress_steps(team)}


def test_new_packet_waits_on_the_admin_to_record_and_forward():
    steps = admin_progress_steps({})

    assert [step["id"] for step in steps] == ["forward", "provost", "president"]
    assert [step["number"] for step in steps] == [7, 8, 9]
    assert [step["isCurrent"] for step in steps] == [True, False, False]
    assert steps[0]["canForward"] is False


def test_admin_can_forward_once_the_fet_packet_is_complete():
    steps = by_id({"isFetForward": True, "hasLetter": True, "hasMemberAgreement": True})

    assert steps["forward"]["canForward"] is True
    assert steps["forward"]["status"] == "Waiting for an admin to record the A&T recommendation"


def test_sent_packet_shows_the_recorded_a_t_recommendation():
    steps = by_id({"hasAtRecommendation": True, "isAtRecommended": True, "isAtForward": True})

    assert steps["forward"]["isDone"] is True
    assert steps["forward"]["decision"] == "Recommended"
    assert steps["forward"]["status"] == "Sent to Provost: Recommended"


A_T_RECOMMENDED = {
    "hasAtRecommendation": True, "isAtRecommended": True, "isAtForward": True,
    "isProvostForward": True, "isPresApprove": True,
}


def test_recommendation_carries_down_to_the_provost_and_president():
    steps = by_id(A_T_RECOMMENDED)

    assert steps["provost"]["status"] == "Recommended"
    assert steps["president"]["status"] == "Recommended"


def test_not_recommended_waits_for_the_provost_to_decide():
    steps = by_id({"hasAtRecommendation": True, "isAtForward": True})

    assert steps["forward"]["isNegative"] is True
    assert steps["provost"]["status"] == "Awaiting Provost recommendation"
    assert steps["provost"]["isCurrent"] is True


def test_a_recorded_decision_wins_over_the_automatic_one():
    steps = by_id({
        "hasAtRecommendation": True, "isAtRecommended": True, "isAtForward": True,
        "hasProvostDecision": True, "isProvostForward": False,
    })

    assert steps["provost"]["decision"] == "Not recommended"
    assert steps["president"]["status"] == "Awaiting President recommendation"


def test_board_step_only_for_board_review_types():
    assert "board" not in by_id({})
    assert by_id({"goesToBoard": True, "hasBoardDecision": True, "isBotApprove": True})["board"]["status"] == "Approved"


def test_ending_a_review_early_stops_the_steps_with_nothing_current():
    steps = admin_progress_steps({
        "isFetForward": True, "hasAtRecommendation": True, "isAtRecommended": True, "endedEarlyAt": "2026-11-19",
    })

    assert not any(step["isCurrent"] for step in steps)
    assert steps[0]["status"] == "Not reached: review ended early"


def test_provost_recommend_after_a_t_not_recommend_leaves_the_president_to_choose():
    steps = by_id({
        "hasAtRecommendation": True, "isAtForward": True, "goesToBoard": True,
        "hasProvostDecision": True, "isProvostForward": True,
    })

    assert steps["provost"]["decision"] == "Recommended"
    assert steps["president"]["isDone"] is False
    assert steps["president"]["isCurrent"] is True
    assert steps["president"]["status"] == "Awaiting President recommendation"
    assert steps["board"]["status"] == "Waiting for decision"


def test_president_decision_after_a_provost_not_recommend_is_shown():
    steps = by_id({
        "hasAtRecommendation": True, "isAtForward": True,
        "hasProvostDecision": True, "isProvostForward": False,
        "hasPresidentDecision": True, "isPresApprove": False,
    })

    assert steps["provost"]["isNegative"] is True
    assert steps["president"]["decision"] == "Not recommended"
    assert not any(step["isCurrent"] for step in admin_progress_steps({
        "isAtForward": True, "hasProvostDecision": True, "hasPresidentDecision": True,
    }))
