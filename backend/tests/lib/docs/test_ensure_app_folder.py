import json

import pytest

from app.lib.docs import graph_items
from app.lib.docs.graph_error import GraphError

ROOT_CHILDREN = "https://graph.microsoft.com/v1.0/drives/drive-1/root/children"


def _fake_request(status, calls):
    def fake(url, data=b"", method="GET", content_type=None):
        calls.append({"url": url, "body": json.loads(data), "method": method})

        return status, {}, b"{}"

    return fake


@pytest.mark.parametrize("status", [201, 409])
def test_creates_app_files_at_the_drive_root_or_keeps_the_existing_one(monkeypatch, status):
    calls = []
    monkeypatch.setattr(graph_items, "drive_id", lambda: "drive-1")
    monkeypatch.setattr(graph_items, "_request", _fake_request(status, calls))

    graph_items.ensure_app_folder()

    assert calls == [{
        "url": ROOT_CHILDREN,
        "body": {
            "name": "app-files",
            "folder": {},
            "@microsoft.graph.conflictBehavior": "fail",
        },
        "method": "POST",
    }]


def test_other_graph_errors_are_raised(monkeypatch):
    monkeypatch.setattr(graph_items, "drive_id", lambda: "drive-1")
    monkeypatch.setattr(graph_items, "_request", _fake_request(403, []))

    with pytest.raises(GraphError):
        graph_items.ensure_app_folder()
