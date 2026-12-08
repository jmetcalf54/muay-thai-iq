import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app


def test_safe_defaults() -> None:
    settings = Settings()
    assert settings.environment == "local"
    assert settings.app_name == "Muay Thai IQ"


def test_environment_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MUAY_THAI_IQ_ENVIRONMENT", "test")
    monkeypatch.setenv("MUAY_THAI_IQ_APP_NAME", "Test API")
    assert Settings().environment == "test"
    assert create_app().title == "Test API"


@pytest.mark.parametrize(
    ("name", "value", "field"),
    [
        ("MUAY_THAI_IQ_ENVIRONMENT", "unsupported", "environment"),
        ("MUAY_THAI_IQ_APP_NAME", "", "app_name"),
    ],
)
def test_invalid_configuration_prevents_app_creation(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str, field: str
) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError) as error:
        create_app()
    assert error.value.errors()[0]["loc"] == (field,)
