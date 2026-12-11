from app.lib.fet_forms.form_c import empty_form_c_payload
from app.lib.fet_forms.form_d import empty_form_d_payload
from app.lib.fet_forms.form_pdf_html import (
    DISSENT_TITLE,
    form_c_html,
    form_d_html,
    html_digest,
    synopsis_html,
)


def test_form_c_html_shows_the_class_header_and_each_criterion():
    payload = empty_form_c_payload({"formType": "c1", "facultyName": "Jane Doe"})
    payload["courseObserved"] = "ENGL 1010"
    payload["numberOfStudents"] = "24"
    payload["criteria"][0]["rating"] = "Meets Expectations"
    payload["criteria"][0]["moments"] = "Students worked in pairs"

    html = form_c_html(payload, {"reviewerName": "Sam Lee"})

    assert "Course Observation Form (Face-to-Face)" in html
    assert "Form C1" in html
    assert "Number of Students" in html
    assert "Sam Lee" in html
    assert "1. Class activities are aligned with course outcomes." in html
    assert "Students worked in pairs" in html
    assert "5. Based upon your observation" in html


def test_form_c_html_leaves_class_fields_off_the_online_form():
    html = form_c_html(empty_form_c_payload({"formType": "c2"}))

    assert "Course Observation Form (Online)" in html
    assert "Number of Students" not in html
    assert "2B. Instructor creates a personalized environment" in html


def test_form_c_html_lists_evidence_under_its_criterion():
    payload = empty_form_c_payload({"formType": "c1"})
    evidence = [{"criterionIndex": 1, "name": "handout.pdf"}]

    html = form_c_html(payload, {"evidence": evidence})

    assert "Attached evidence" in html
    assert "handout.pdf" in html


def test_form_text_is_escaped_and_keeps_line_breaks():
    payload = empty_form_c_payload({"formType": "c1"})
    payload["strengths"] = "<script>alert(1)</script>\nSecond line"

    html = form_c_html(payload)

    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "<br>Second line" in html


def test_form_d_html_includes_sections_and_acknowledgments():
    payload = empty_form_d_payload({"facultyName": "Jane Doe", "reviewerName": "Sam Lee"})
    payload["criteria"]["service"][3]["impression"] = "Exceeds Expectations"
    acknowledgments = [
        {"name": "Sam Lee", "role": "Lead", "status": "agreed", "decidedAt": "2026-11-02T10:00:00Z"},
        {"name": "Ana Ruiz", "role": "Member", "status": "disagreed", "decidedAt": "2026-11-03T09:00:00Z"},
        {"name": "Kim Park", "role": "Member", "status": "pending", "decidedAt": None},
    ]

    html = form_d_html(payload, {"acknowledgments": acknowledgments})

    assert "Comprehensive Review (Form D)" in html
    assert "Service and Professionalism" in html
    assert "4. Engaged in Recruitment and Retention Goals" in html
    assert "Exceeds Expectations" in html
    assert "FET Member Agreement" in html
    assert "Disagreed" in html
    assert "2026-11-03" in html
    assert "Not yet decided" in html


def test_dissent_html_uses_its_own_title_and_skips_acknowledgments():
    html = form_d_html(empty_form_d_payload(), {
        "title": DISSENT_TITLE,
        "subtitle": "Dissenting review by Ana Ruiz",
    })

    assert DISSENT_TITLE in html
    assert "Dissenting review by Ana Ruiz" in html
    assert "FET Member Agreement" not in html


def test_synopsis_html_shows_the_candidate_and_notes():
    html = synopsis_html("Met with the candidate.", {
        "candidateName": "Jane Doe",
        "reviewLabel": "FET Tenure 2026",
    })

    assert "A&amp;T Interview Synopsis" in html
    assert "Jane Doe" in html
    assert "FET Tenure 2026" in html
    assert "Met with the candidate." in html


def test_digest_changes_only_when_the_content_changes():
    payload = empty_form_c_payload({"formType": "c1"})
    first = html_digest(form_c_html(payload))

    assert html_digest(form_c_html(payload)) == first

    payload["questions"] = "Why group work?"

    assert html_digest(form_c_html(payload)) != first
