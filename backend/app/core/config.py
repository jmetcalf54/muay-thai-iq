from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Non-secret settings read from the process environment at app creation."""

    model_config = SettingsConfigDict(env_prefix="MUAY_THAI_IQ_")

    app_name: str = Field(default="Muay Thai IQ", min_length=1)
    environment: Literal["local", "test"] = "local"
