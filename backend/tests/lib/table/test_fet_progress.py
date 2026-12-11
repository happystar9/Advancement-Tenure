from app.lib.table.fet_progress import fet_progress
from app.lib.table.table_rows import to_review_table_row

STEP_IDS = ["dossier", "observation", "comprehensive", "letter", "responses", "packet", "atc", "provost", "president"]

LETTER_SIGNED = {
    "observationCount": 2,
    "hasComprehensiveReview": True,
    "hasFetLetter": True,
    "allFetMembersAgreed": True,
}


def _by_id(steps):
    return {step["id"]: step for step in steps}


def _current(steps):
    return [step["id"] for step in steps if step["isCurrent"]]


def test_lists_every_step_in_order():
    assert [step["id"] for step in fet_progress({})] == STEP_IDS


def test_new_review_is_current_on_observations():
    steps = _by_id(fet_progress({}))

    assert steps["dossier"]["status"] == "Done"
    assert steps["observation"]["status"] == "Not started"
    assert steps["observation"]["isCurrent"] is True


def test_unreviewed_dossier_counts_members():
    assert _by_id(fet_progress({"unreviewedDossierCount": 1}))["dossier"]["detail"] == "1 team member has not reviewed it"
    assert _by_id(fet_progress({"unreviewedDossierCount": 3}))["dossier"]["detail"] == "3 team members have not reviewed it"


def test_letter_waits_for_signatures():
    steps = _by_id(fet_progress({**LETTER_SIGNED, "allFetMembersAgreed": False}))

    assert steps["letter"]["status"] == "In progress"
    assert steps["letter"]["isCurrent"] is True


def test_sent_letter_waits_on_responses():
    steps = _by_id(fet_progress({**LETTER_SIGNED, "letterSentAt": "2026-10-01T00:00:00Z"}))

    assert steps["responses"]["status"] == "In progress"
    assert _current(fet_progress({**LETTER_SIGNED, "letterSentAt": "2026-10-01"})) == ["responses"]


def test_forwarded_packet_sits_with_atc():
    steps = _by_id(fet_progress({**LETTER_SIGNED, "hasResponse": True, "isFetForward": True}))

    assert steps["packet"]["status"] == "Done"
    assert steps["atc"]["status"] == "In progress"
    assert steps["atc"]["isCurrent"] is True


def test_president_decision_goes_to_board_only_for_board_types():
    decided = {**LETTER_SIGNED, "hasResponse": True, "isFetForward": True, "isPresApprove": True}

    assert _by_id(fet_progress({**decided, "reviewType": "tenure"}))["president"]["detail"] == "Sent to the Board"
    assert _by_id(fet_progress({**decided, "reviewType": "interim"}))["president"]["detail"] == "Decision recorded"
    assert _current(fet_progress({**decided, "reviewType": "interim"})) == []


def test_review_rows_carry_the_progress():
    row = to_review_table_row({"id": 1, "facultyId": 2, **LETTER_SIGNED}, has_fet=True)

    assert [step["id"] for step in row["fetProgress"]] == STEP_IDS


SENT = {**LETTER_SIGNED, "isFetForward": True, "unreviewedDossierCount": 2}
AT_FORWARDED = {**SENT, "isAtForward": True, "atChangedAt": "2026-11-17T18:00:00Z"}


def _current_labels(steps):
    return [step["currentLabel"] for step in steps if step["isCurrent"]]


def test_sent_packet_skips_unfinished_fet_work_steps():
    steps = fet_progress(SENT)

    assert _current(steps) == ["atc"]
    assert _current_labels(steps) == ["Sent to A&T"]


def test_packet_at_the_provost_and_president_is_current_on_the_provost():
    steps = _by_id(fet_progress(AT_FORWARDED))

    assert steps["atc"]["status"] == "Done"
    assert steps["provost"]["detail"] == "Packet is with the Provost"
    assert steps["president"]["detail"] == "Packet is with the President"
    assert _current(fet_progress(AT_FORWARDED)) == ["provost"]


def test_provost_not_recommend_moves_the_packet_on_to_the_president():
    item = {**AT_FORWARDED, "isProvostForward": False, "provostChangedAt": "2026-11-20"}
    steps = _by_id(fet_progress(item))

    assert steps["provost"]["status"] == "Done"
    assert steps["provost"]["detail"] == "Not recommended"
    assert steps["president"]["detail"] == "Packet is with the President"
    assert _current(fet_progress(item)) == ["president"]


def test_president_denial_after_a_provost_not_recommend_ends_the_review():
    item = {
        **AT_FORWARDED, "reviewType": "tenure", "isProvostForward": False, "provostChangedAt": "2026-11-20",
        "isPresApprove": False, "presChangedAt": "2026-11-21",
    }
    steps = _by_id(fet_progress(item))

    assert steps["president"]["status"] == "Done"
    assert steps["president"]["detail"] == "Not approved"
    assert steps["board"]["status"] == "Not started"
    assert _current(fet_progress(item)) == []


def test_president_deciding_before_the_provost_moves_past_the_provost():
    item = {**AT_FORWARDED, "reviewType": "interim", "isPresApprove": True, "presChangedAt": "2026-11-21"}
    steps = _by_id(fet_progress(item))

    assert steps["provost"]["detail"] == "No recommendation recorded"
    assert _current(fet_progress(item)) == []


def test_board_bound_packet_waits_on_the_board_then_finishes():
    item = {**AT_FORWARDED, "reviewType": "tenure", "isProvostForward": True, "isPresApprove": True}

    assert _current(fet_progress(item)) == ["board"]
    assert _by_id(fet_progress(item))["board"]["detail"] == "Waiting on the Board vote"

    approved = _by_id(fet_progress({**item, "isBotApprove": True}))

    assert approved["board"]["detail"] == "Approved"
    assert _current(fet_progress({**item, "isBotApprove": True})) == []


def test_ended_early_review_has_no_current_step():
    assert _current(fet_progress({**LETTER_SIGNED, "endedEarlyAt": "2026-11-19"})) == []
    assert _current(fet_progress({**SENT, "endedEarlyAt": "2026-11-19"})) == []


def test_fet_work_steps_keep_their_own_label_in_the_column():
    assert _current_labels(fet_progress({**LETTER_SIGNED, "letterSentAt": "2026-10-01"})) == ["Responses"]
