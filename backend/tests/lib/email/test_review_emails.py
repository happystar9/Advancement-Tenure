from datetime import date, datetime

from app.lib.email import admin_emails, candidate_emails, chair_dean_emails, fet_emails
from app.lib.email.review_context import NO_DATE, format_date
from tests.lib.email.sample_context import member, sample_context


def addresses(emails):
    return [email["recipient"]["email"] for email in emails]


def test_format_date_reads_like_a_person_wrote_it():
    assert format_date("2027-01-15") == "Friday, January 15, 2027"
    assert format_date(date(2027, 3, 1)) == "Monday, March 1, 2027"
    assert format_date(datetime(2027, 3, 1, 9, 30)) == "Monday, March 1, 2027"
    assert format_date(None) == NO_DATE


def test_review_started_lists_the_key_dates_for_the_candidate():
    [email] = candidate_emails.review_started(sample_context())

    assert email["subject"] == "Your tenure review has started"
    assert "- Dossier due: Friday, January 15, 2027" in email["content"]["paragraphs"][1]
    assert email["content"]["paragraphs"][-1] == "If you have any questions, contact your Division Dean or Academic Affairs."


def test_returned_dossier_quotes_the_note_and_each_return_is_its_own_email():
    [first] = candidate_emails.dossier_returned(sample_context(), "Add your CV.", "2027-01-08")
    [second] = candidate_emails.dossier_returned(sample_context(), "Add your CV.", "2027-01-12")

    assert '"Add your CV."' in first["content"]["paragraphs"]
    assert first["content"]["paragraphs"][-1] == "Please make the changes and submit it again by Friday, January 15, 2027."
    assert first["dedupeKey"] != second["dedupeKey"]


def test_stage_change_names_the_stage_and_never_a_decision():
    [email] = candidate_emails.stage_changed(sample_context(), "at", "A&T committee review")

    assert email["content"]["paragraphs"] == ["Your tenure review has moved to the next stage: A&T committee review."]


def test_added_to_team_words_the_lead_and_members_differently():
    lead, other = fet_emails.added_to_team(sample_context())

    assert lead["subject"] == "You are leading the FET for Riley Park"
    assert "You are the FET lead." in lead["content"]["paragraphs"][0]
    assert other["subject"] == "You are on the FET for Riley Park"
    assert "Your FET lead is Sam Ortiz." in other["content"]["paragraphs"][0]
    assert lead["dedupeKey"].endswith(":lead") and other["dedupeKey"].endswith(":member")


def test_letter_upload_skips_the_uploader_and_says_when_marks_were_cleared():
    emails = fet_emails.letter_uploaded(sample_context(), 4, True, "v2")

    assert addresses(emails) == ["jordan@example.edu"]
    assert "Earlier agreements were cleared" in emails[0]["content"]["paragraphs"][0]


def test_team_ready_waits_for_every_mark():
    waiting = sample_context(fet=[member(4, "Sam", "Ortiz", True, True, True), member(5, "Jordan", "Lee", False, True, None)])
    ready = sample_context(fet=[member(4, "Sam", "Ortiz", True, True, True), member(5, "Jordan", "Lee", False, False, True)])

    assert fet_emails.team_ready(waiting) == []

    [email] = fet_emails.team_ready(ready)
    assert addresses([email]) == ["sam@example.edu"]
    assert email["content"]["paragraphs"][0].startswith("Every member has marked the letter")


def test_member_disagreed_tells_the_lead_but_not_about_the_lead():
    [email] = fet_emails.member_disagreed(sample_context(), 5, fet_emails.COMPREHENSIVE_DOCUMENT)

    assert addresses([email]) == ["sam@example.edu"]
    assert "Jordan Lee did not agree with the Comprehensive Review" in email["content"]["paragraphs"][0]
    assert fet_emails.member_disagreed(sample_context(), 4, fet_emails.LETTER_DOCUMENT) == []


def test_chair_and_dean_each_get_their_own_title():
    emails = chair_dean_emails.letter_ready_for_response(sample_context())

    assert addresses(emails) == ["casey@example.edu", "dana@example.edu"]
    assert "As department chair" in emails[0]["content"]["paragraphs"][0]
    assert "As division dean" in emails[1]["content"]["paragraphs"][0]


def test_response_goes_to_everyone_but_the_responder():
    emails = chair_dean_emails.response_submitted(sample_context(), "dean", 3, "Dana Avery", 2)

    assert addresses(emails) == ["riley@example.edu", "casey@example.edu", "sam@example.edu", "jordan@example.edu"]
    assert emails[0]["subject"] == "Your division dean responded to your FET letter"
    assert emails[1]["subject"] == "The division dean responded to the FET letter for Riley Park"
    assert emails[1]["content"]["paragraphs"][0].endswith("Responses received so far: 2 of 3.")


def test_candidate_response_is_described_from_the_readers_side():
    emails = chair_dean_emails.response_submitted(sample_context(), "candidate", 1, "Riley Park", 1)

    assert "riley@example.edu" not in addresses(emails)
    assert emails[0]["subject"] == "The candidate responded to the FET letter for Riley Park"


def test_packet_emails_go_to_admins_and_the_committee():
    admins = [{"firstName": "Amy", "email": "amy@example.edu"}]
    [sent] = admin_emails.packet_sent_to_at(admins, sample_context(), "t1")
    [committee] = admin_emails.packet_ready_for_at([{"firstName": "Lee", "email": "lee@example.edu"}], sample_context())

    assert sent["code"] == "A3"
    assert sent["subject"] == "Packet sent to A&T: Riley Park"
    assert sent["content"]["paragraphs"][1].startswith("After the committee meets, record its recommendation")
    assert "can't add or change it after you send" in sent["content"]["paragraphs"][1]
    assert committee["subject"] == "New packet for the A&T committee: Riley Park"


def test_buttons_open_the_right_role_review_and_page(monkeypatch):
    monkeypatch.setenv("APP_BASE_URL", "http://app")
    context = sample_context()

    [started] = candidate_emails.review_started(context)
    lead, other = fet_emails.added_to_team(context)

    assert started["content"]["action"]["url"] == "http://app/open?as=faculty_member&to=%2Fhome"
    assert lead["content"]["action"]["url"] == "http://app/open?as=fet_lead&to=%2Fhome&review=7"
    assert other["content"]["action"]["url"] == "http://app/open?as=fet_member&to=%2Fhome&review=7"


def test_each_reader_of_a_response_gets_their_own_page(monkeypatch):
    monkeypatch.setenv("APP_BASE_URL", "http://app")

    emails = chair_dean_emails.response_submitted(sample_context(), "dean", 3, "Dana Avery", 2)
    urls = {email["recipient"]["email"]: email["content"]["action"]["url"] for email in emails}

    assert "as=faculty_member" in urls["riley@example.edu"] and "fet-letter" in urls["riley@example.edu"]
    assert "as=department_chair" in urls["casey@example.edu"] and "letters" in urls["casey@example.edu"]
    assert "as=fet_lead" in urls["sam@example.edu"] and "review=7" in urls["sam@example.edu"]


def test_a_new_version_of_a_response_is_announced_as_an_update():
    first = chair_dean_emails.response_submitted(sample_context(), "dean", 3, "Dana Avery", 2)
    updated = chair_dean_emails.response_submitted(sample_context(), "dean", 3, "Dana Avery", 2, revision_id=41)
    again = chair_dean_emails.response_submitted(sample_context(), "dean", 3, "Dana Avery", 2, revision_id=42)

    assert addresses(updated) == addresses(first)
    assert updated[0]["subject"] == "Your division dean updated their response to your FET letter"
    assert updated[1]["subject"] == "The division dean updated their response to the FET letter for Riley Park"
    assert len({first[0]["dedupeKey"], updated[0]["dedupeKey"], again[0]["dedupeKey"]}) == 3
