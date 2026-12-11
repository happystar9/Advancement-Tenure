from unittest.mock import AsyncMock

import pytest

from app.lib.email import admin_emails, review_notifications


@pytest.fixture(autouse=True)
def no_email_lookups(monkeypatch):
    """Handlers queue emails after they save. Tests never reach a database, so the lookups
    that find who to email return nothing unless a test sets them up itself."""
    monkeypatch.setattr(review_notifications, "load_review_context", AsyncMock(return_value=None))
    monkeypatch.setattr(admin_emails, "find_staff_by_role_name", AsyncMock(return_value=[]))
