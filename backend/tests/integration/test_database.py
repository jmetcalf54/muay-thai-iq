from collections.abc import Iterator
from typing import Annotated
from uuid import uuid4

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import Engine, Integer, String, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from sqlalchemy.pool import QueuePool

from app.db.session import get_session
from app.main import create_app

pytestmark = pytest.mark.postgres


@pytest.fixture
def probe(pg_engine: Engine) -> Iterator[type[DeclarativeBase]]:
    # Test-only metadata, deliberately separate from production Base/migrations.
    schema = "probe_" + uuid4().hex

    class TestBase(DeclarativeBase):
        pass

    class Probe(TestBase):
        __tablename__ = "probe"
        __table_args__ = {"schema": schema}
        id: Mapped[int] = mapped_column(Integer, primary_key=True)
        value: Mapped[str] = mapped_column(String, unique=True)

    with pg_engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        TestBase.metadata.create_all(connection)
    try:
        yield Probe
    finally:
        with pg_engine.begin() as connection:
            TestBase.metadata.drop_all(connection)
            connection.execute(text(f'DROP SCHEMA "{schema}"'))


def test_commit_survives_independent_session(
    pg_engine: Engine, probe: type[DeclarativeBase]
) -> None:
    factory = sessionmaker(pg_engine)
    with factory() as session, session.begin():
        session.add(probe(value="persisted"))
        session.flush()
    with factory() as independent:
        assert independent.scalar(select(func.count()).select_from(probe)) == 1


def test_failure_rolls_back_entire_operation(
    pg_engine: Engine, probe: type[DeclarativeBase]
) -> None:
    factory = sessionmaker(pg_engine)
    with factory() as session:
        with pytest.raises(IntegrityError), session.begin():
            session.add(probe(value="duplicate"))
            session.flush()
            session.add(probe(value="duplicate"))
            session.flush()
        # begin() has rolled back, leaving the session usable too.
        assert session.scalar(select(func.count()).select_from(probe)) == 0
    with factory() as independent:
        assert independent.scalar(select(func.count()).select_from(probe)) == 0


@pytest.mark.parametrize("fail", [False, True])
def test_request_dependency_never_commits_and_releases_connection(
    pg_engine: Engine, probe: type[DeclarativeBase], fail: bool
) -> None:
    app = create_app()

    @app.post("/test-write")
    def write(session: Annotated[Session, Depends(get_session)]) -> dict[str, bool]:
        session.add(probe(value="uncommitted"))
        session.flush()
        if fail:
            raise RuntimeError("test failure")
        return {"ok": True}

    with TestClient(app, raise_server_exceptions=False) as client:
        app.state.session_factory = sessionmaker(pg_engine)
        assert client.post("/test-write").status_code == (500 if fail else 200)
        assert isinstance(pg_engine.pool, QueuePool)
        assert pg_engine.pool.checkedout() == 0
    with pg_engine.connect() as connection:
        assert connection.scalar(select(func.count()).select_from(probe)) == 0


def test_each_probe_starts_empty(
    pg_engine: Engine, probe: type[DeclarativeBase]
) -> None:
    with pg_engine.connect() as connection:
        assert connection.scalar(select(func.count()).select_from(probe)) == 0


def test_test_cluster_has_no_development_database_or_role(pg_engine: Engine) -> None:
    with pg_engine.connect() as connection:
        version = connection.scalar(text("SHOW server_version_num"))
        assert int(version) // 10000 == 18
        assert (
            connection.scalar(
                text(
                    "SELECT count(*) FROM pg_database "
                    "WHERE datname = 'muay_thai_iq_dev'"
                )
            )
            == 0
        )
        assert (
            connection.scalar(
                text("SELECT count(*) FROM pg_roles WHERE rolname = 'muay_thai_iq_dev'")
            )
            == 0
        )
