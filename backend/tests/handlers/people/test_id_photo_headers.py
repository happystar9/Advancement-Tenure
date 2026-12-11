import asyncio

from app.handlers.people import people_handlers
from app.lib.file_response_headers import FILE_CONTENT_SECURITY_POLICY


def test_id_photo_is_sandboxed_and_still_cached(monkeypatch):
    monkeypatch.setattr(people_handlers, "fetch_id_photo", lambda _badger_id: (b"jpeg-bytes", "image/jpeg"))

    response = asyncio.run(people_handlers.handle_get_id_photo("00234231"))

    assert response.headers["content-security-policy"] == FILE_CONTENT_SECURITY_POLICY
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == people_handlers.ID_PHOTO_CACHE_CONTROL
