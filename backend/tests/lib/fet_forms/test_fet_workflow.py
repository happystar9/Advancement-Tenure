from app.lib.fet_forms.fet_workflow import fet_workflow, step_due

VIEWER = "10"
OTHER = "11"
REVIEWED = {"hasReviewedDossier": True}
PREPARED = {"hasReviewedDossier": True, "hasPreparedComprehensive": True}
LETTER_DONE = {"hasLetter": True, "hasMemberAgreement": True, "hasLetterSent": True}
VIEWER_AGREED = [{"facultyId": VIEWER, "status": "agreed"}]


def observed(*ids, status="submitted"):
    return [{"observer_faculty_id": faculty_id, "status": status} for faculty_id in ids]


def team(viewer_flags=None, team_flags=None, is_lead=False):
    return {
        "roster": [
            {"id": VIEWER, "name": "Viewer", "role": "Lead" if is_lead else "Member", **(viewer_flags or {})},
            {"id": OTHER, "name": "Other", "role": "Member" if is_lead else "Lead"},
        ],
        **(team_flags or {}),
    }


def workflow(team_value, observations=(), comprehensive_status=None, acknowledgments=(), agreements=()):
    return fet_workflow(
        viewer_id=VIEWER,
        team=team_value,
        observations=list(observations),
        comprehensive_status=comprehensive_status,
        acknowledgments=list(acknowledgments),
        agreements=list(agreements),
    )


def step(*args, **kwargs):
    return workflow(*args, **kwargs)["currentStepId"]


def test_starts_on_the_dossier_and_moves_to_observation_once_reviewed():
    assert step(team()) == "faculty"
    assert step(team(REVIEWED)) == "observation"


def test_draft_observations_do_not_count():
    assert step(team(REVIEWED), observed(VIEWER, status="draft")) == "observation"
    assert step(team(REVIEWED), observed(VIEWER)) == "prepare-comprehensive"


def test_lead_waits_for_every_member_observation():
    assert step(team(REVIEWED, is_lead=True), observed(VIEWER)) == "observation"
    assert step(team(REVIEWED, is_lead=True), observed(VIEWER, OTHER)) == "prepare-comprehensive"


def test_comprehensive_needs_submission_and_the_viewers_answer():
    both = observed(VIEWER, OTHER)

    assert step(team(PREPARED), both) == "comprehensive"
    assert step(team(PREPARED), both, "submitted") == "comprehensive"
    assert step(team(PREPARED), both, acknowledgments=VIEWER_AGREED) == "comprehensive"
    assert step(team(PREPARED), both, "submitted", VIEWER_AGREED) == "letter"


def test_letter_must_be_uploaded_agreed_and_sent():
    both = observed(VIEWER, OTHER)
    unsent = team(PREPARED, {"hasLetter": True, "hasMemberAgreement": True})

    assert step(unsent, both, "submitted", VIEWER_AGREED) == "letter"
    assert step(team(PREPARED, LETTER_DONE), both, "submitted", VIEWER_AGREED) == "packet"


def test_tones_mark_earlier_done_and_later_idle():
    tones = workflow(team(PREPARED), observed(VIEWER, OTHER))["tones"]

    assert tones == {
        "faculty": "done",
        "observation": "done",
        "prepare-comprehensive": "done",
        "comprehensive": "action",
        "letter": "idle",
        "packet": "idle",
    }


def test_draft_comprehensive_and_lead_observation_show_waiting():
    assert workflow(team(PREPARED), observed(VIEWER, OTHER), "draft")["tones"]["comprehensive"] == "waiting"
    assert workflow(team(REVIEWED, is_lead=True), observed(VIEWER))["tones"]["observation"] == "waiting"


def test_only_the_lead_acts_on_the_packet_until_it_is_submitted():
    flags = {**LETTER_DONE, "hasResponse": True}
    args = (observed(VIEWER, OTHER), "submitted", VIEWER_AGREED)

    assert workflow(team(PREPARED, flags, is_lead=True), *args)["tones"]["packet"] == "action"
    assert workflow(team(PREPARED, flags), *args)["tones"]["packet"] == "waiting"
    assert workflow(team(PREPARED, {**flags, "isFinalSubmitted": True}, is_lead=True), *args)["tones"]["packet"] == "done"


def test_member_checks_list_who_finished_each_shared_step():
    checks = workflow(
        team(REVIEWED),
        observed(VIEWER),
        acknowledgments=[{"facultyId": OTHER, "status": "disagreed"}],
        agreements=VIEWER_AGREED,
    )["memberChecks"]

    assert [(row["id"], row["isChecked"]) for row in checks["observation"]] == [(VIEWER, True), (OTHER, False)]
    assert [(row["id"], row["isChecked"]) for row in checks["comprehensive"]] == [(VIEWER, False), (OTHER, True)]
    assert [(row["id"], row["isChecked"]) for row in checks["letter"]] == [(VIEWER, True), (OTHER, False)]


DEADLINES = {
    "observationDue": "2026-12-01",
    "comprehensiveDue": "2027-01-15",
    "letterDue": "2027-02-01",
    "responseDue": "2027-02-15",
    "packetDue": "2027-03-01",
}


def test_step_due_maps_each_step_to_its_deadline():
    base = {"deadlines": DEADLINES}

    assert step_due(base, "faculty") == "2026-12-01"
    assert step_due(base, "prepare-comprehensive") == "2027-01-15"
    assert step_due(base, "letter") == "2027-02-01"
    assert step_due({**base, "hasLetterSent": True}, "packet") == "2027-02-15"
    assert step_due({**base, "hasLetterSent": True, "hasResponse": True}, "packet") == "2027-03-01"


def test_step_due_is_blank_once_the_packet_has_gone():
    assert step_due({"deadlines": DEADLINES, "isFetForward": True}, "letter") == ""
    assert step_due({"deadlines": DEADLINES, "isFinalSubmitted": True}, "packet") == ""


def test_packet_is_done_once_the_fet_sends_it_to_atc():
    flags = {**LETTER_DONE, "hasResponse": True, "isFetForward": True}
    args = (observed(VIEWER, OTHER), "submitted", VIEWER_AGREED)

    assert workflow(team(PREPARED, flags, is_lead=True), *args)["tones"]["packet"] == "done"


def test_overdue_flags_come_from_the_team_minus_finished_steps():
    overdue = {"dossierDue": True, "letterDue": True, "responseDue": False, "packetDue": False}
    value = team(REVIEWED, {"deadlines": {"dossierDue": "2020-01-24"}, "deadlineOverdue": overdue})
    result = workflow(value)

    assert result["dueOverdue"]["dossierDue"] is False
    assert result["dueOverdue"]["letterDue"] is True
    assert result["isStepOverdue"] is False


def test_the_current_step_is_overdue_when_its_deadline_is():
    overdue = {"dossierDue": False, "letterDue": True, "responseDue": False, "packetDue": False}
    value = team(PREPARED, {"deadlines": {"letterDue": "2020-03-06"}, "deadlineOverdue": overdue})
    agreed = [{"facultyId": VIEWER, "status": "acknowledged"}]
    result = workflow(value, observations=observed(VIEWER), comprehensive_status="submitted", acknowledgments=agreed)

    assert result["currentStepId"] == "letter"
    assert result["stepDue"] == "2020-03-06"
    assert result["isStepOverdue"] is True
