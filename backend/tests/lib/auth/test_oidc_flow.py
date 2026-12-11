import json

from app.lib.auth.oidc import authorization_url, exchange_code

CONFIG = {
    "client_id": "client",
    "client_secret": "secret",
    "redirect_uri": "http://localhost:8021/api/auth/callback",
    "scope": "openid profile email",
}


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False


def test_authorization_url_uses_pkce_and_leaves_out_the_secret(monkeypatch):
    monkeypatch.setattr(
        "app.lib.auth.oidc.load_discovery",
        lambda: ({"authorization_endpoint": "https://idp.example/auth"}, CONFIG),
    )
    url = authorization_url("state-1", "verifier-1")

    assert url.startswith("https://idp.example/auth?")
    assert "code_challenge_method=S256" in url
    assert "client_id=client" in url
    assert "client_secret" not in url


def test_exchange_posts_the_secret_and_verifier(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout=0):
        captured["body"] = request.data.decode("utf-8")
        captured["url"] = request.full_url

        return FakeResponse({"access_token": "access", "expires_in": 10})

    monkeypatch.setattr("app.lib.auth.oidc.urlopen", fake_urlopen)
    monkeypatch.setattr("app.lib.auth.oidc.load_oidc_config", lambda: CONFIG)
    monkeypatch.setattr(
        "app.lib.auth.oidc.load_discovery",
        lambda: ({"token_endpoint": "https://idp.example/token"}, CONFIG),
    )
    tokens = exchange_code("code-1", "verifier-1")

    assert tokens["access_token"] == "access"
    assert captured["url"] == "https://idp.example/token"
    assert "grant_type=authorization_code" in captured["body"]
    assert "client_secret=secret" in captured["body"]
    assert "code_verifier=verifier-1" in captured["body"]
    assert "redirect_uri=http%3A%2F%2Flocalhost%3A8021%2Fapi%2Fauth%2Fcallback" in captured["body"]
