import asyncio
from unittest.mock import AsyncMock

import pytest

from app.lib.fet_forms import form_pdf_refresh


@pytest.fixture
def refresh(monkeypatch):
    synopsis_pdf = AsyncMock()
    monkeypatch.setattr(form_pdf_refresh, "refresh_fet_packet_pdfs", AsyncMock())
    monkeypatch.setattr(form_pdf_refresh, "refresh_synopsis_pdf", synopsis_pdf)

    return synopsis_pdf


@pytest.mark.parametrize(("is_forwarded", "is_built"), [(True, True), (False, False), (None, False)])
def test_a_t_letter_pdf_is_only_refreshed_once_the_packet_is_sent(monkeypatch, refresh, is_forwarded, is_built):
    monkeypatch.setattr(form_pdf_refresh, "find_at_forward", AsyncMock(return_value=is_forwarded))

    asyncio.run(form_pdf_refresh.refresh_review_pdfs(7))

    assert refresh.await_count == (1 if is_built else 0)
