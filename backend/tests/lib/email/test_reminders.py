from datetime import date

from app.lib.email import reminders_fet, reminders_oversight, reminders_review
from app.lib.email.email_settings import effective_settings
from tests.lib.email.sample_context import member, sample_context, with_review

SETTINGS = effective_settings({})
ADMINS = [{"id": 90, "firstName": "Amy", "email": "amy@example.edu"}]
NO_PROGRESS = {"letterUploadedAt": None, "comprehensiveSubmittedAt": None, "responderIds": set()}


def to(emails):
    return [email["recipient"]["email"] for email in emails]


def unsubmitted():
    return with_review(sample_context(), submitted_at=None, aa_status=None)


def shared(**review):
    return with_review(sample_context(), lor_sent_at="2027-03-12T09:00:00", **review)


def test_dossier_reminder_gets_more_urgent_and_names_the_rule_when_late():
    [soon] = reminders_review.dossier_due(unsubmitted(), date(2027, 1, 13), SETTINGS)
    [late] = reminders_review.dossier_due(unsubmitted(), date(2027, 1, 18), SETTINGS)

    assert soon["subject"] == "Your dossier is due this Friday"
    assert late["subject"] == "Your dossier is past due"
    assert "Interim and tenure reviews cannot be skipped." in late["content"]["paragraphs"][0]
    assert late["kind"] == "reminder"


def test_submitted_dossier_gets_no_reminder():
    assert reminders_review.dossier_due(sample_context(), date(2027, 1, 13), SETTINGS) == []


def test_dean_hears_first_then_academic_affairs_from_the_due_date():
    wednesday = reminders_oversight.dossier_behind(unsubmitted(), date(2027, 1, 13), SETTINGS, ADMINS)
    friday = reminders_oversight.dossier_behind(unsubmitted(), date(2027, 1, 15), SETTINGS, ADMINS)

    assert to(wednesday) == ["dana@example.edu"]
    assert to(friday) == ["dana@example.edu", "amy@example.edu"]
    assert friday[1]["subject"] == "A dossier is due today and not submitted"
    assert "casey@example.edu" not in to(friday)


def test_response_reminders_skip_whoever_already_responded():
    progress = {**NO_PROGRESS, "responderIds": {2}}

    candidate = reminders_review.candidate_response_due(shared(), progress, date(2027, 3, 24), SETTINGS)
    chair_dean = reminders_review.chair_dean_response_due(shared(), progress, date(2027, 3, 24), SETTINGS)

    assert to(candidate) == ["riley@example.edu"]
    assert to(chair_dean) == ["dana@example.edu"]


def test_chair_and_dean_overdue_repeats_until_the_packet_goes_to_at():
    [late] = reminders_review.chair_dean_response_due(shared(), {**NO_PROGRESS, "responderIds": {2}}, date(2027, 3, 29), SETTINGS)
    sent = reminders_review.chair_dean_response_due(shared(fet_forward=True), NO_PROGRESS, date(2027, 3, 29), SETTINGS)

    assert late["subject"] == "Your response for Riley Park is overdue"
    assert reminders_review.candidate_response_due(shared(), NO_PROGRESS, date(2027, 3, 29), SETTINGS) == []
    assert sent == []


def test_observation_reminder_goes_to_members_without_one():
    context = sample_context(fet=[member(4, "Sam", "Ortiz", True), {**member(5, "Jordan", "Lee", False), "observationsSubmitted": 1}])

    [email] = reminders_fet.observation_due(context, date(2027, 2, 24), SETTINGS)

    assert to([email]) == ["sam@example.edu"]
    assert email["subject"] == "Course observation for Riley Park due this Friday"
    assert "completed by Friday, February 26, 2027" in email["content"]["paragraphs"][0]


def test_agreement_nudge_comes_two_weekdays_after_the_upload():
    progress = {**NO_PROGRESS, "letterUploadedAt": "2027-03-01T15:00:00"}

    nudges = reminders_fet.agreement_needed(sample_context(), progress, date(2027, 3, 3), SETTINGS)

    assert to(nudges) == ["sam@example.edu", "jordan@example.edu"]
    assert nudges[0]["subject"] == "Waiting on you: FET letter for Riley Park"
    assert reminders_fet.agreement_needed(sample_context(), progress, date(2027, 3, 4), SETTINGS) == []


def test_lead_hears_when_the_response_window_closes_short():
    [email] = reminders_fet.response_window_closed(shared(), {**NO_PROGRESS, "responderIds": {1, 2}}, date(2027, 3, 29))

    assert to([email]) == ["sam@example.edu"]
    assert email["kind"] == "notification"
    assert "Responses received: 2 of 3" in email["content"]["paragraphs"][0]


def test_monday_lists_for_academic_affairs():
    waiting = with_review(sample_context(), aa_status="pending")
    late = unsubmitted()
    monday, tuesday = date(2027, 1, 18), date(2027, 1, 19)
    lines = reminders_oversight.overdue_steps(late, NO_PROGRESS, monday)

    [a2] = reminders_oversight.dossiers_waiting([waiting], monday, ADMINS)
    [a4] = reminders_oversight.overdue_summary(lines, 1, monday, ADMINS)

    assert a2["subject"] == "1 dossier is waiting for approval"
    assert "Riley Park (English), submitted January 8" in a2["content"]["paragraphs"][1]
    assert a4["subject"] == "Overdue this week: 1 step"
    assert reminders_oversight.dossiers_waiting([waiting], tuesday, ADMINS) == []


def test_provost_hears_weekly_while_a_packet_waits():
    context = with_review(sample_context(), at_forward=True, at_changed_at="2027-03-10T12:00:00")
    people = {"provost": [{"firstName": "Pat", "email": "pat@example.edu"}], "president": []}

    assert to(reminders_oversight.decisions_needed([context], date(2027, 3, 15), SETTINGS, people)) == ["pat@example.edu"]
    assert reminders_oversight.decisions_needed([context], date(2027, 3, 16), SETTINGS, people) == []
    decided = with_review(context, provost_forward=True)
    assert reminders_oversight.decisions_needed([decided], date(2027, 3, 22), SETTINGS, people) == []
