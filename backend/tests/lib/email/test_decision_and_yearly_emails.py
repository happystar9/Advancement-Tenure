from datetime import date

from app.lib.email import advancement_emails, decision_emails, fet_needed
from app.lib.email.email_settings import effective_settings
from tests.lib.email.sample_context import sample_context, with_review

PROVOSTS = [{"firstName": "Pat", "email": "pat@example.edu"}]
PRESIDENTS = [{"firstName": "Lou", "email": "lou@example.edu"}]
DEANS = {"Humanities": [{"firstName": "Dana", "email": "dana@example.edu"}]}
SETTINGS = effective_settings({})


def test_packet_sent_says_recommended_when_at_recommended():
    provost, president = decision_emails.packet_sent(PROVOSTS, PRESIDENTS, sample_context(), "e1")

    assert provost["code"] == "O2" and president["code"] == "O3"
    assert provost["subject"] == "Packet sent to you: Riley Park"
    assert "marked as recommended unless you change it" in provost["content"]["paragraphs"][0]
    assert "marked as approved unless you change it" in president["content"]["paragraphs"][0]


def test_packet_sent_asks_for_a_choice_when_at_did_not_recommend():
    context = with_review(sample_context(), at_recommend=False)

    provost, president = decision_emails.packet_sent(PROVOSTS, PRESIDENTS, context, "e1")

    assert provost["subject"] == "Your decision is needed: Riley Park"
    assert "The A&T committee did not recommend it, so it is not marked as recommended." in provost["content"]["paragraphs"][0]
    assert "so it is not marked as approved" in president["content"]["paragraphs"][0]


def test_president_hears_when_the_provost_declines_unless_already_chosen():
    [email] = decision_emails.provost_declined(PRESIDENTS, sample_context(), "e2")
    chosen = with_review(sample_context(), pres_changed_at="2027-04-01T10:00:00")

    assert "The Provost marked the tenure packet for Riley Park as Do not recommend" in email["content"]["paragraphs"][0]
    assert decision_emails.provost_declined(PRESIDENTS, chosen, "e2") == []


def test_provost_decline_after_at_did_not_recommend_does_not_say_approval_was_removed():
    context = with_review(sample_context(), at_recommend=False)

    [email] = decision_emails.provost_declined(PRESIDENTS, context, "e2")
    paragraph = email["content"]["paragraphs"][0]

    assert "The A&T committee did not recommend the tenure packet for Riley Park" in paragraph
    assert "the Provost also marked it Do not recommend. Your decision is still needed." in paragraph
    assert "no longer marked as approved" not in paragraph


def test_president_hears_when_the_provost_recommends_a_packet_at_did_not_recommend():
    context = with_review(sample_context(), at_recommend=False)

    [email] = decision_emails.provost_recommended(PRESIDENTS, context, "e3")

    assert email["code"] == "O3"
    assert email["subject"] == "Your decision is needed: Riley Park"
    assert "did not recommend the tenure packet for Riley Park, but the Provost marked it Recommend" in (
        email["content"]["paragraphs"][0]
    )


def test_provost_recommend_sends_nothing_when_at_recommended_or_the_president_chose():
    chosen = with_review(sample_context(), at_recommend=False, pres_changed_at="2027-04-01T10:00:00")

    assert decision_emails.provost_recommended(PRESIDENTS, sample_context(), "e3") == []
    assert decision_emails.provost_recommended(PRESIDENTS, chosen, "e3") == []


def entry(name, due, division="Humanities"):
    return {"facultyId": name, "name": name, "department": "English", "division": division, "reviewType": "tenure", "due": due}


def test_deans_hear_at_each_lead_time_with_everyone_at_that_step():
    due = date(2027, 1, 15)
    entries = [entry("Ann Lee", due), entry("Bo Kim", due), entry("Cy Fox", due, division="Science")]

    [heads_up] = fet_needed.fet_needed_reminders(entries, DEANS, date(2026, 11, 16), SETTINGS)
    [soon] = fet_needed.fet_needed_reminders(entries, DEANS, date(2027, 1, 8), SETTINGS)

    assert heads_up["subject"] == "Faculty in your division need an FET"
    assert "2 faculty in your division" in heads_up["content"]["paragraphs"][0]
    assert "- Ann Lee (English), tenure review, dossier due Friday, January 15, 2027" in heads_up["content"]["paragraphs"][1]
    assert soon["subject"] == "FETs needed by Friday, January 15, 2027"


def test_faculty_needed_now_are_listed_on_mondays():
    entries = [entry("Ann Lee", None)]

    assert len(fet_needed.fet_needed_reminders(entries, DEANS, date(2027, 1, 18), SETTINGS)) == 1
    assert fet_needed.fet_needed_reminders(entries, DEANS, date(2027, 1, 19), SETTINGS) == []


def test_advancement_email_waits_for_both_dates_and_goes_once_a_year():
    unset = effective_settings({})
    both = effective_settings({"advancement_email_date": "03-01", "advancement_optin_date": "04-01"})

    assert advancement_emails.is_send_day(date(2027, 3, 1), unset) is False
    assert advancement_emails.is_send_day(date(2027, 3, 1), both) is True
    assert advancement_emails.apply_by(date(2027, 3, 1), both) == date(2027, 4, 1)


def test_advancement_email_goes_only_to_eligible_faculty_who_have_not_applied():
    both = effective_settings({"advancement_email_date": "03-01", "advancement_optin_date": "04-01"})
    people = [
        ({"firstName": "Ann", "email": "ann@example.edu"}, {"status": "eligible", "wantsAdvancement": None, "targetRankLabel": "Associate Professor"}),
        ({"firstName": "Bo", "email": "bo@example.edu"}, {"status": "eligible", "wantsAdvancement": True}),
        ({"firstName": "Cy", "email": "cy@example.edu"}, {"status": "waiting", "wantsAdvancement": None}),
    ]

    [email] = advancement_emails.eligibility_emails(people, date(2027, 3, 1), both)

    assert email["recipient"]["email"] == "ann@example.edu"
    assert "advancement to Associate Professor" in email["content"]["paragraphs"][0]
    assert "apply by Thursday, April 1, 2027" in email["content"]["paragraphs"][1]
