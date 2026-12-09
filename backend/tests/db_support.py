from pydantic import SecretStr
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from app.core.config import Settings


def guarded_test_settings(value: str | None) -> Settings:
    """Fail closed before connecting or executing any migration/test DDL."""
    if not value:
        raise ValueError(
            "Set TEST_DATABASE_URL for explicitly requested database tests"
        )
    try:
        url = make_url(value)
        valid = (
            url.drivername == "postgresql+psycopg"
            and url.host == "127.0.0.1"
            and url.port == 5434
            and url.database == "muay_thai_iq_test"
            and url.username == "muay_thai_iq_test"
            and bool(url.password)
            and not url.query
        )
    except ArgumentError, ValueError:
        valid = False
    if not valid:
        raise ValueError("Database tests require the isolated Compose test target")
    return Settings(environment="test", database_url=SecretStr(value))
