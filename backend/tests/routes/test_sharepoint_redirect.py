import json

from app.routes.common import sharepoint_redirect

MISSING = "This folder has not been created in SharePoint yet"


def test_redirects_to_sharepoint_url():
    response = sharepoint_redirect({"status": 302, "url": "https://snow.sharepoint.com/sites/at/x"}, MISSING)

    assert response.status_code == 302
    assert response.headers["location"] == "https://snow.sharepoint.com/sites/at/x"


def test_url_off_sharepoint_becomes_404():
    response = sharepoint_redirect({"status": 302, "url": "https://evil.example.com/x"}, MISSING)

    assert response.status_code == 404
    assert json.loads(bytes(response.body)) == {"error": MISSING}


def test_missing_url_becomes_404():
    response = sharepoint_redirect({"status": 302, "url": None}, MISSING)

    assert response.status_code == 404


def test_non_redirect_result_passes_through():
    response = sharepoint_redirect({"status": 200, "json": {"ok": True}}, MISSING)

    assert response.status_code == 200
    assert json.loads(bytes(response.body)) == {"ok": True}
