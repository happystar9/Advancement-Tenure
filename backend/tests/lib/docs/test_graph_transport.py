import socket
from urllib.error import URLError
from urllib.request import Request

import pytest

from app.lib.docs import graph_transport


def stub_open(monkeypatch, outcomes):
    calls = []

    def fake_open(request, follow_redirect):
        calls.append(request)
        outcome = outcomes[len(calls) - 1]

        if isinstance(outcome, Exception):
            raise outcome

        return outcome

    monkeypatch.setattr(graph_transport, "_open", fake_open)
    monkeypatch.setattr(graph_transport.time, "sleep", lambda _seconds: None)

    return calls


def dns_failure():
    return URLError(socket.gaierror(-5, "No address associated with hostname"))


def test_a_failed_name_lookup_is_retried(monkeypatch):
    calls = stub_open(monkeypatch, [dns_failure(), (200, {}, b"ok")])

    status, _headers, body = graph_transport.send_request(Request("https://graph.example/a"), False)

    assert (status, body) == (200, b"ok")
    assert len(calls) == 2


def test_lookups_that_keep_failing_report_sharepoint_unreachable(monkeypatch):
    calls = stub_open(monkeypatch, [dns_failure()] * graph_transport.DNS_TRIES)

    with pytest.raises(OSError, match="Could not reach SharePoint"):
        graph_transport.send_request(Request("https://graph.example/a"), False)

    assert len(calls) == graph_transport.DNS_TRIES


def test_other_network_errors_are_not_retried(monkeypatch):
    calls = stub_open(monkeypatch, [URLError(ConnectionResetError()), (200, {}, b"ok")])

    with pytest.raises(OSError, match="Could not reach SharePoint"):
        graph_transport.send_request(Request("https://graph.example/a", method="POST"), False)

    assert len(calls) == 1
