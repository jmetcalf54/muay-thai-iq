import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(autouse=True)
def clean_settings_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make tests independent of the developer's application settings."""
    for name in os.environ:
        if name.upper().startswith("MUAY_THAI_IQ_"):
            monkeypatch.delenv(name)


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as test_client:
        yield test_client
