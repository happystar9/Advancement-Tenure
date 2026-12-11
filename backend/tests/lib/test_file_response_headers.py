from app.lib.file_response_headers import FILE_CONTENT_SECURITY_POLICY, file_response_headers


def test_sandboxes_the_file_and_blocks_mime_sniffing():
    headers = file_response_headers()

    assert headers["Content-Security-Policy"] == (
        "sandbox; default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'"
    )
    assert headers["X-Content-Type-Options"] == "nosniff"


def test_keeps_the_headers_a_handler_already_set():
    headers = file_response_headers({"Content-Disposition": 'inline; filename="a.svg"'})

    assert headers["Content-Disposition"] == 'inline; filename="a.svg"'
    assert headers["Content-Security-Policy"] == FILE_CONTENT_SECURITY_POLICY


def test_a_handler_cannot_loosen_the_policy():
    headers = file_response_headers({"Content-Security-Policy": "default-src *"})

    assert headers["Content-Security-Policy"] == FILE_CONTENT_SECURITY_POLICY


def test_does_not_change_the_headers_passed_in():
    passed = {"Cache-Control": "private, no-store"}

    file_response_headers(passed)

    assert passed == {"Cache-Control": "private, no-store"}
