from app.lib.email import email_templates as templates

CONTENT = {
    "greeting": "Hi Dana,",
    "paragraphs": ["First <b>line</b>.", "- one\n- two"],
    "action": {"label": "Open it", "url": "http://app.test/home?view=dossiers&x=1"},
}


def test_render_message_has_text_html_and_settings_link():
    text, html = templates.render_message(CONTENT, "http://app.test/notification-settings")

    assert text.startswith("Hi Dana,\n\nFirst <b>line</b>.")
    assert "Open it: http://app.test/home?view=dossiers&x=1" in text
    assert text.endswith("Change how you get these emails: http://app.test/notification-settings")
    assert "First &lt;b&gt;line&lt;/b&gt;." in html
    assert "- one<br>- two" in html
    assert 'href="http://app.test/home?view=dossiers&amp;x=1"' in html
    assert "Snow College" in html and "Change how you get these emails" in html


def test_render_message_leaves_out_links_it_does_not_have():
    text, html = templates.render_message({**CONTENT, "action": {"label": "Open it", "url": None}}, None)

    assert "Open it" not in text and "Open it" not in html
    assert "Change how you get these emails" not in text + html


def test_summary_subject_counts_each_section():
    assert templates.summary_subject(1, 2) == "Faculty Reviews: 1 to do, 2 updates"
    assert templates.summary_subject(0, 1) == "Faculty Reviews: 1 update"
    assert templates.summary_subject(3, 0) == "Faculty Reviews: 3 to do"


def test_render_summary_lists_sections_in_order():
    subject, text, html = templates.render_summary(
        "Dana",
        [{"line": "Dossier past due", "url": "http://app.test/a"}],
        [{"line": "Riley responded", "url": None}],
        "http://app.test/home",
        "http://app.test/notification-settings",
    )

    assert subject == "Faculty Reviews: 1 to do, 1 update"
    assert text.index("NEEDS ATTENTION") < text.index("UPDATES")
    assert "- Dossier past due (http://app.test/a)" in text
    assert "- Riley responded" in text
    assert "Good morning, Dana." in html


def test_summary_shows_reminder_details_under_the_line():
    _subject, text, html = templates.render_summary(
        "Dana", [{"line": "Your dossier is due this Friday", "url": None, "detail": ["First.", "a\nb"]}], [], None, None,
    )

    assert "- Your dossier is due this Friday\n  First.\n  a\n  b" in text
    assert "<strong>Your dossier is due this Friday</strong>" in html
    assert "a<br>b" in html
