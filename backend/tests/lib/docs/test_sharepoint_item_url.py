import json

from app.lib.docs import graph_items

WEB_URL = "https://snow.sharepoint.com/sites/advancement/Shared%20Documents/app-files/plan.docx"


def _request_returning(url):
    body = json.dumps({"webUrl": url}).encode("utf-8")

    def respond(_request_url):
        return 200, {}, body

    return respond


def test_reads_the_sharepoint_address_stored_for_the_file(monkeypatch):
    monkeypatch.setattr(graph_items, "_item_url", lambda path, error, suffix: "https://graph.example/item")
    monkeypatch.setattr(graph_items, "_request", _request_returning(WEB_URL))

    assert graph_items.item_web_url("Jane Doe/Dossiers/plan.docx") == WEB_URL


def test_rejects_an_address_outside_sharepoint(monkeypatch):
    monkeypatch.setattr(graph_items, "_item_url", lambda path, error, suffix: "https://graph.example/item")
    monkeypatch.setattr(
        graph_items,
        "_request",
        _request_returning("https://files.example/plan.docx"),
    )

    try:
        graph_items.item_web_url("Jane Doe/Dossiers/plan.docx")
    except OSError as error:
        assert str(error) == "File not found"
        return

    raise AssertionError("expected the address to be rejected")


def test_sharepoint_address_must_be_https_on_a_sharepoint_host():
    assert graph_items.sharepoint_browser_url(WEB_URL) is True
    assert graph_items.sharepoint_browser_url("https://sharepoint.com/file.csv") is True
    assert graph_items.sharepoint_browser_url("http://snow.sharepoint.com/file.csv") is False
    assert graph_items.sharepoint_browser_url("https://notsharepoint.com/file.csv") is False
    assert graph_items.sharepoint_browser_url("https://snow.sharepoint.com.evil.com/file.csv") is False
    assert graph_items.sharepoint_browser_url("") is False
    assert graph_items.sharepoint_browser_url(None) is False


def test_view_link_is_the_organization_sharing_address(monkeypatch):
    link_url = "https://snow.sharepoint.com/:b:/s/advancement/abc123"
    body = json.dumps({"link": {"webUrl": link_url}}).encode("utf-8")
    sent = {}

    def respond(request_url, data, method, content_type):
        sent.update({"url": request_url, "data": json.loads(data), "method": method})

        return 200, {}, body

    monkeypatch.setattr(graph_items, "_item_url", lambda path, error, suffix: f"https://graph.example/item{suffix}")
    monkeypatch.setattr(graph_items, "_request", respond)

    assert graph_items.item_view_link("samples/CV.pdf") == link_url
    assert sent["url"].endswith(":/createLink")
    assert sent["method"] == "POST"
    assert sent["data"] == {"type": "view", "scope": "organization"}
