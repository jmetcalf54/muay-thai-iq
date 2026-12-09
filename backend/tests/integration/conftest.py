import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import create_database_engine
from tests.db_support import guarded_test_settings


@pytest.fixture(scope="session")
def pg_engine() -> Iterator[Engine]:
    try:
        settings = guarded_test_settings(os.environ.get("TEST_DATABASE_URL"))
    except ValueError as error:
        pytest.fail(str(error), pytrace=False)
    engine = create_database_engine(settings)
    try:
        try:
            with engine.connect() as connection:
                identity = connection.execute(
                    text("SELECT current_database(), current_user")
                ).one()
                if tuple(identity) != ("muay_thai_iq_test", "muay_thai_iq_test"):
                    pytest.fail("Unexpected test database identity", pytrace=False)
        except SQLAlchemyError:
            pytest.fail("Isolated PostgreSQL test database unavailable", pytrace=False)
        yield engine
    finally:
        engine.dispose()
