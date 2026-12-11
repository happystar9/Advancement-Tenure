from app.lib.email import send_email as mail


def test_config_is_none_until_host_and_port_are_set(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "mailpit")
    monkeypatch.setenv("SMTP_PORT", "")

    assert mail.smtp_config() is None

    monkeypatch.setenv("SMTP_PORT", "not-a-port")

    assert mail.smtp_config() is None


def test_config_falls_back_to_the_default_sender(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", " mailpit ")
    monkeypatch.setenv("SMTP_PORT", "1025")
    monkeypatch.setenv("EMAIL_FROM", "")

    assert mail.smtp_config() == {"host": "mailpit", "port": 1025, "sender": mail.DEFAULT_FROM}


def test_config_uses_the_configured_sender(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "mailpit")
    monkeypatch.setenv("SMTP_PORT", "1025")
    monkeypatch.setenv("EMAIL_FROM", "advancement@example.edu")

    config = mail.smtp_config()

    assert config is not None
    assert config["sender"] == "advancement@example.edu"


def test_build_message_sets_headers_and_body():
    message = mail.build_message("from@example.edu", "to@example.edu", "Hello", "Body text")

    assert message["From"] == "from@example.edu"
    assert message["To"] == "to@example.edu"
    assert message["Subject"] == "Hello"
    assert message.get_content().strip() == "Body text"


def test_build_message_adds_an_html_part_when_given():
    message = mail.build_message("from@example.edu", "to@example.edu", "Hello", "Plain", "<p>Formatted</p>")

    plain = message.get_body(("plain",))
    html = message.get_body(("html",))

    assert plain is not None and html is not None
    assert plain.get_content().strip() == "Plain"
    assert html.get_content().strip() == "<p>Formatted</p>"


def test_sending_is_off_unless_turned_on(monkeypatch):
    monkeypatch.delenv("EMAIL_SENDING_ENABLED", raising=False)

    assert mail.is_sending_enabled() is False

    for value, expected in [("true", True), ("TRUE", True), ("1", True), ("false", False), ("", False), ("nope", False)]:
        monkeypatch.setenv("EMAIL_SENDING_ENABLED", value)

        assert mail.is_sending_enabled() is expected
