"""Where one FET member stands in the six FET steps, how each step should look to them, and
which members have finished the shared steps. Built from the team, its submitted
observations, Form D and its acknowledgments, and the letter agreements.
"""

FET_STEPS = ("faculty", "observation", "prepare-comprehensive", "comprehensive", "letter", "packet")
DECIDED_STATUSES = frozenset({"agreed", "disagreed", "acknowledged"})

# The deadline a member is working toward at each step; the packet step waits on responses first.
STEP_DEADLINES = {
    "faculty": "observationDue",
    "observation": "observationDue",
    "prepare-comprehensive": "comprehensiveDue",
    "comprehensive": "comprehensiveDue",
    "letter": "letterDue",
}

# The step whose completion meets each deadline the workflow cards show.
DEADLINE_STEPS = {
    "dossierDue": "faculty",
    "letterDue": "letter",
    "responseDue": "packet",
    "packetDue": "packet",
}


def submitted_observer_ids(observations):
    return {
        str(item.get("observer_faculty_id"))
        for item in observations or []
        if item.get("status") == "submitted" and item.get("observer_faculty_id")
    }


def _member(team, faculty_id):
    return next((row for row in team.get("roster") or [] if str(row.get("id")) == str(faculty_id)), None)


def _has_decided(rows, faculty_id):
    row = next((item for item in rows or [] if str(item.get("facultyId")) == str(faculty_id)), None)

    return bool(row) and row.get("status") in DECIDED_STATUSES


class WorkflowFacts:
    """The answers the step rules need, for one viewer on one team."""

    def __init__(self, *, viewer_id, is_lead, team, observations, comprehensive_status, acknowledgments, agreements):
        member = _member(team, viewer_id) or {}
        observer_ids = submitted_observer_ids(observations)
        roster = team.get("roster") or []

        self.team = team
        self.is_lead = is_lead
        self.comprehensive_status = comprehensive_status
        self.has_reviewed_dossier = bool(member.get("hasReviewedDossier"))
        self.has_prepared_comprehensive = bool(member.get("hasPreparedComprehensive"))
        self.has_observation = str(viewer_id) in observer_ids
        self.has_every_observation = bool(roster) and all(str(row.get("id")) in observer_ids for row in roster)
        self.is_comprehensive_done = comprehensive_status == "submitted" and _has_decided(acknowledgments, viewer_id)
        self.has_agreed_letter = _has_decided(agreements, viewer_id)
        self.is_letter_ready = bool(team.get("hasLetter") and team.get("hasMemberAgreement") and team.get("hasLetterSent"))


def current_step_id(facts):
    if not facts.has_reviewed_dossier:
        return "faculty"

    if not facts.has_observation or (facts.is_lead and not facts.has_every_observation):
        return "observation"

    if not facts.has_prepared_comprehensive:
        return "prepare-comprehensive"

    if not facts.is_comprehensive_done:
        return "comprehensive"

    if not facts.is_letter_ready:
        return "letter"

    return "packet"


def _letter_tone(facts):
    if not facts.team.get("hasLetter"):
        return "action" if facts.is_lead else "waiting"

    return "waiting" if facts.has_agreed_letter else "action"


def _packet_tone(facts):
    # The FET's part ends when it sends the packet to A&T; isFinalSubmitted is A&T forwarding it on.
    if facts.team.get("isFetForward") or facts.team.get("isFinalSubmitted"):
        return "done"

    if facts.team.get("hasLetterSent") and not facts.team.get("hasResponse"):
        return "waiting"

    return "action" if facts.is_lead else "waiting"


def _current_tone(step_id, facts):
    if step_id == "observation":
        return "waiting" if facts.has_observation else "action"

    if step_id == "comprehensive" and facts.comprehensive_status == "draft":
        return "waiting"

    if step_id == "letter":
        return _letter_tone(facts)

    if step_id == "packet":
        return _packet_tone(facts)

    return "action"


def step_tones(facts):
    """done before the current step, idle after it; finished solo steps stay done."""
    current_at = FET_STEPS.index(current_step_id(facts))
    tones = {}

    for at, step_id in enumerate(FET_STEPS):
        if at < current_at:
            tones[step_id] = "done"
        elif at > current_at:
            tones[step_id] = "idle"
        else:
            tones[step_id] = _current_tone(step_id, facts)

    if facts.has_reviewed_dossier:
        tones["faculty"] = "done"

    if facts.has_prepared_comprehensive:
        tones["prepare-comprehensive"] = "done"

    if facts.is_comprehensive_done:
        tones["comprehensive"] = "done"

    return tones


def _roster_checks(roster, is_done):
    return [
        {"id": str(row.get("id")), "label": row.get("name") or "Member", "isChecked": bool(is_done(row))}
        for row in roster or []
    ]


def member_checks(team, observations, acknowledgments, agreements):
    """Which members finished each shared step: observation submitted, Form D and letter decided."""
    roster = team.get("roster") or []
    observer_ids = submitted_observer_ids(observations)

    return {
        "observation": _roster_checks(roster, lambda row: str(row.get("id")) in observer_ids),
        "comprehensive": _roster_checks(roster, lambda row: _has_decided(acknowledgments, row.get("id"))),
        "letter": _roster_checks(roster, lambda row: _has_decided(agreements, row.get("id"))),
    }


def _step_due_key(team, step_id):
    if team.get("isFetForward") or team.get("isFinalSubmitted"):
        return None

    if step_id == "packet":
        return "responseDue" if team.get("hasLetterSent") and not team.get("hasResponse") else "packetDue"

    return STEP_DEADLINES.get(step_id)


def step_due(team, step_id):
    """The due date for this step, or "" once the packet has gone to A&T."""
    key = _step_due_key(team, step_id)

    return ((team.get("deadlines") or {}).get(key) or "") if key else ""


def is_step_overdue(team, step_id):
    """The viewer's current step is unfinished, so its due date is overdue whenever the team's is."""
    key = _step_due_key(team, step_id)

    return bool(key) and bool(step_due(team, step_id)) and bool((team.get("deadlineOverdue") or {}).get(key))


def due_overdue(team, tones):
    """The team's overdue deadlines, minus any whose step this viewer has finished."""
    team_overdue = team.get("deadlineOverdue") or {}

    return {
        key: bool(team_overdue.get(key)) and tones.get(step_id) != "done"
        for key, step_id in DEADLINE_STEPS.items()
    }


def fet_workflow(*, viewer_id, team, observations, comprehensive_status, acknowledgments, agreements):
    member = _member(team, viewer_id)
    is_lead = bool(member) and member.get("role") == "Lead"
    facts = WorkflowFacts(
        viewer_id=viewer_id,
        is_lead=is_lead,
        team=team,
        observations=observations,
        comprehensive_status=comprehensive_status,
        acknowledgments=acknowledgments,
        agreements=agreements,
    )

    step_id = current_step_id(facts)
    tones = step_tones(facts)

    return {
        "facultyId": str(viewer_id) if viewer_id is not None else None,
        "isLead": is_lead,
        "currentStepId": step_id,
        "stepDue": step_due(team, step_id),
        "isStepOverdue": is_step_overdue(team, step_id),
        "tones": tones,
        "dueOverdue": due_overdue(team, tones),
        "memberChecks": member_checks(team, observations, acknowledgments, agreements),
    }
