from app.lib.content_disposition import content_disposition_header


def test_defaults_to_inline_for_browser_viewing():
    assert content_disposition_header("report.pdf") == 'inline; filename="report.pdf"'


def test_marks_a_file_as_an_attachment_for_download():
    assert (
        content_disposition_header("report.pdf", "attachment")
        == 'attachment; filename="report.pdf"'
    )


def test_strips_quotes_and_line_breaks_from_the_filename():
    assert content_disposition_header('bad"\nname.pdf') == 'inline; filename="bad__name.pdf"'


def test_uses_the_fallback_when_the_name_is_missing():
    assert content_disposition_header(None, "attachment", "notes") == 'attachment; filename="notes"'


def test_curly_apostrophe_gets_an_ascii_filename_and_a_utf8_filename_star():
    assert content_disposition_header("Smith’s CV.pdf") == (
        "inline; filename=\"Smith_s CV.pdf\"; filename*=UTF-8''Smith%E2%80%99s%20CV.pdf"
    )


def test_accented_letters_keep_their_base_letter_in_the_ascii_filename():
    header = content_disposition_header("José Peña.pdf")

    assert header.startswith('inline; filename="Jose Pena.pdf"; ')
    assert header.endswith("filename*=UTF-8''Jos%C3%A9%20Pe%C3%B1a.pdf")


def test_cjk_and_emoji_names_encode_as_latin1():
    for name in ("報告.pdf", "notes \U0001F600.pdf"):
        header = content_disposition_header(name, "attachment")

        header.encode("latin-1")
        assert "filename*=UTF-8''" in header


def test_backslash_is_not_left_in_the_quoted_filename():
    assert content_disposition_header("a\\b.pdf") == 'inline; filename="a_b.pdf"'
