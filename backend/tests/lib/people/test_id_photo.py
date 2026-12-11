from email.message import Message
from urllib.error import HTTPError, URLError

from app.lib.people.id_photo import fetch_id_photo, id_photo_url, is_valid_badger_id


class FakeResponse:
    def __init__(self, body, content_type):
        self.body = body
        self.headers = {"Content-Type": content_type}

    def read(self, _limit=None):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def test_badger_id_builds_the_same_origin_api_photo_url():
    assert id_photo_url("00234231") == "/api/people/photos/00234231"


def test_badger_id_is_trimmed():
    assert id_photo_url(" 00234231 ") == "/api/people/photos/00234231"


def test_missing_badger_id_has_no_photo():
    assert id_photo_url(None) is None
    assert id_photo_url("") is None
    assert id_photo_url("   ") is None


def test_only_letter_and_digit_badger_ids_are_valid():
    assert is_valid_badger_id("00234231")
    assert is_valid_badger_id("D00234231")
    assert not is_valid_badger_id("")
    assert not is_valid_badger_id(None)
    assert not is_valid_badger_id("../secret")
    assert not is_valid_badger_id("123?x=1")
    assert not is_valid_badger_id("123.jpg")
    assert not is_valid_badger_id("D123\n")


def test_fetch_returns_the_photo_without_forwarding_credentials(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout=0):
        captured["url"] = request.full_url
        captured["headers"] = {name.lower() for name in request.headers}

        return FakeResponse(b"jpeg-bytes", "image/jpeg")

    monkeypatch.setattr("app.lib.people.id_photo.urlopen", fake_urlopen)

    assert fetch_id_photo("00234231") == (b"jpeg-bytes", "image/jpeg")
    assert captured["url"] == "https://idphotos.snow.edu/00234231.jpg"
    assert "cookie" not in captured["headers"]
    assert "authorization" not in captured["headers"]


def test_fetch_rejects_invalid_ids_without_calling_out(monkeypatch):
    def fail_urlopen(_request, timeout=0):
        raise AssertionError("should not fetch")

    monkeypatch.setattr("app.lib.people.id_photo.urlopen", fail_urlopen)

    assert fetch_id_photo("../etc/passwd") is None


def test_fetch_returns_none_when_the_photo_host_has_no_photo(monkeypatch):
    def missing_urlopen(request, timeout=0):
        raise HTTPError(request.full_url, 404, "Not Found", Message(), None)

    monkeypatch.setattr("app.lib.people.id_photo.urlopen", missing_urlopen)

    assert fetch_id_photo("00234231") is None


def test_fetch_returns_none_when_the_photo_host_is_unreachable(monkeypatch):
    def unreachable_urlopen(_request, timeout=0):
        raise URLError("timed out")

    monkeypatch.setattr("app.lib.people.id_photo.urlopen", unreachable_urlopen)

    assert fetch_id_photo("00234231") is None


def test_fetch_ignores_responses_that_are_not_images(monkeypatch):
    monkeypatch.setattr(
        "app.lib.people.id_photo.urlopen",
        lambda _request, timeout=0: FakeResponse(b"<html>", "text/html"),
    )

    assert fetch_id_photo("00234231") is None
