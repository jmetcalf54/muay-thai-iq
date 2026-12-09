from collections.abc import Iterator
from typing import cast

from fastapi import Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


class DatabaseNotConfiguredError(Exception):
    """The optional database configuration was not supplied."""


def create_database_engine(settings: Settings) -> Engine:
    if settings.database_url is None:
        raise DatabaseNotConfiguredError
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_size=5,
        max_overflow=0,
        pool_timeout=2,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=2000"},
        hide_parameters=True,
    )


def get_session(request: Request) -> Iterator[Session]:
    """Release/rollback on every exit; the operation owns explicit commits."""
    factory = cast(sessionmaker[Session] | None, request.app.state.session_factory)
    if factory is None:
        raise DatabaseNotConfiguredError
    with factory() as session:
        yield session
