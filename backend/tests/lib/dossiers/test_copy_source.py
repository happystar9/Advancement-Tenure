import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.errors import HttpError
from app.repositories.dossiers.dossier_copy import find_copy_source


def test_annual_source_is_rejected(monkeypatch):
    monkeypatch.setattr(
        "app.repositories.dossiers.dossier_copy.find_past_dossier",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.repositories.dossiers.dossier_copy.query",
        AsyncMock(return_value=SimpleNamespace(rows=[{
            "review_type": "annual",
            "submitted_at": "2024-05-01T00:00:00",
        }])),
    )

    with pytest.raises(HttpError) as raised:
        asyncio.run(find_copy_source(4, 9))

    assert raised.value.status_code == 400
    assert str(raised.value) == "Past annual reviews cannot be copied"


def test_missing_source_is_not_an_annual_review(monkeypatch):
    monkeypatch.setattr(
        "app.repositories.dossiers.dossier_copy.find_past_dossier",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.repositories.dossiers.dossier_copy.query",
        AsyncMock(return_value=SimpleNamespace(rows=[])),
    )

    with pytest.raises(HttpError) as raised:
        asyncio.run(find_copy_source(4, 9))

    assert raised.value.status_code == 404
    assert str(raised.value) == "Past dossier not found"
