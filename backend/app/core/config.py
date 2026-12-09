from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Settings read from process environment; database credentials stay masked."""

    model_config = SettingsConfigDict(
        env_prefix="MUAY_THAI_IQ_", hide_input_in_errors=True
    )

    app_name: str = Field(default="Muay Thai IQ", min_length=1)
    environment: Literal["local", "test"] = "local"
    database_url: SecretStr | None = None

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr | None) -> SecretStr | None:
        if value is None:
            return None
        try:
            url = make_url(value.get_secret_value())
            valid = (
                url.drivername == "postgresql+psycopg"
                and bool(url.host and url.database and url.username and url.password)
                and not url.query
            )
        except ArgumentError, ValueError:
            valid = False
        if not valid:
            raise ValueError("Expected a PostgreSQL psycopg URL without query options")
        return value
