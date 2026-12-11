import os

import pytest

from app.lib.auth import identity as identity_module
from app.lib.docs import graph_client
from app.lib.email import send_email
from app.repositories.banner import banner_source
from tests.integration.fake_sharepoint import FakeSharePoint
from tests.integration.integration_db import create_test_database, run_rolled_back, skip_reason


@pytest.fixture(scope="session")
def integration_database():
    reason = skip_reason()

    if reason and os.environ.get("INTEGRATION_REQUIRED") == "true":
        pytest.fail(f"Integration tests need Postgres: {reason}")

    if reason:
        pytest.skip(f"Integration tests need the compose Postgres: {reason}")

    create_test_database()


@pytest.fixture(autouse=True)
def no_email_lookups():
    """Overrides the unit-test fixture of the same name: here the lookups hit the real database."""


def _refuse(service):
    def refuse(*_args, **_kwargs):
        raise AssertionError(f"Integration tests must never reach {service}")

    return refuse


@pytest.fixture(autouse=True)
def outside_services_blocked(monkeypatch):
    monkeypatch.setattr(graph_client, "_send", _refuse("SharePoint"))
    monkeypatch.setattr(banner_source, "_read_banner", _refuse("Banner"))
    monkeypatch.setattr(send_email.smtplib, "SMTP", _refuse("an SMTP server"))
    monkeypatch.setattr(identity_module, "load_oidc_config", lambda: {"email_claim": "email"})


@pytest.fixture(autouse=True)
def sharepoint(monkeypatch):
    fake = FakeSharePoint()
    fake.install(monkeypatch)

    return fake


@pytest.fixture
def run(integration_database):
    """`run(scenario)` awaits `scenario()` against the test database, then rolls it back."""
    return run_rolled_back
