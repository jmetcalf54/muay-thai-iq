from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, text

pytestmark = pytest.mark.postgres


def test_empty_database_migration_round_trip(pg_engine: Engine) -> None:
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    with pg_engine.begin() as connection:
        # Never reset an unexpectedly populated database, even on the test port.
        tables = inspect(connection).get_table_names(schema="public")
        assert set(tables) <= {"alembic_version"}
        connection.execute(text("DROP TABLE IF EXISTS alembic_version"))
    with pg_engine.connect() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
        assert (
            connection.scalar(text("SELECT version_num FROM alembic_version")) == "0001"
        )
        connection.commit()
        assert inspect(connection).get_table_names(schema="public") == [
            "alembic_version"
        ]
        connection.commit()
        command.downgrade(config, "base")
        assert connection.scalar(text("SELECT count(*) FROM alembic_version")) == 0
        connection.commit()
        command.upgrade(config, "head")
        connection.commit()
        command.check(config)
    with pg_engine.connect() as independent:
        assert (
            independent.scalar(text("SELECT version_num FROM alembic_version"))
            == "0001"
        )
