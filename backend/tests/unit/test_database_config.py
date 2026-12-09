import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from tests.db_support import guarded_test_settings


def test_database_is_optional_and_masked() -> None:
    assert Settings().database_url is None
    settings = Settings(
        database_url=SecretStr("postgresql+psycopg://user:placeholder@127.0.0.1/db")
    )
    assert "placeholder" not in repr(settings)
    assert "placeholder" not in settings.model_dump_json()


@pytest.mark.parametrize(
    "value",
    [
        "",
        "invalid-sensitive-input",
        "sqlite:///temporary.db",
        "postgresql://user:placeholder@localhost/db",
        "postgresql+psycopg://user@localhost/db",
        "postgresql+psycopg://user:placeholder@localhost/db?host=other",
    ],
)
def test_invalid_database_configuration_is_sanitized(value: str) -> None:
    with pytest.raises(ValidationError) as error:
        Settings(database_url=SecretStr(value))
    assert "input_value=" not in str(error.value)
    assert "placeholder" not in str(error.value)


@pytest.mark.parametrize(
    "value",
    [
        None,
        "invalid",
        "postgresql+psycopg://muay_thai_iq_dev:placeholder@127.0.0.1:5433/muay_thai_iq_dev",
        "postgresql+psycopg://muay_thai_iq_test:placeholder@127.0.0.1:5432/muay_thai_iq_test",
        "postgresql+psycopg://muay_thai_iq_test:placeholder@remote:5434/muay_thai_iq_test",
        "postgresql+psycopg://muay_thai_iq_test:placeholder@127.0.0.1:5434/muay_thai_iq_dev",
        "postgresql+psycopg://muay_thai_iq_dev:placeholder@127.0.0.1:5434/muay_thai_iq_test",
        "postgresql+psycopg://muay_thai_iq_test:placeholder@127.0.0.1:5434/muay_thai_iq_test?host=other",
    ],
)
def test_database_test_guard_rejects_unsafe_targets(value: str | None) -> None:
    with pytest.raises(ValueError):
        guarded_test_settings(value)


def test_database_test_guard_accepts_only_test_target() -> None:
    settings = guarded_test_settings(
        "postgresql+psycopg://muay_thai_iq_test:placeholder@127.0.0.1:5434/muay_thai_iq_test"
    )
    assert settings.environment == "test"
