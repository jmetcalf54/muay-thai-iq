from alembic import context

from app.core.config import Settings
from app.db.base import Base
from app.db.session import create_database_engine

# Tests may inject a connection, ensuring migrations use the guarded test target.
connection = context.config.attributes.get("connection")
if connection is not None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
else:
    # Offline generation still needs an explicit URL; never save it in the INI.
    settings = Settings()
    if settings.database_url is None:
        raise RuntimeError("Database configuration is required for migrations")
    if context.is_offline_mode():
        context.configure(
            url=settings.database_url.get_secret_value(),
            target_metadata=Base.metadata,
            literal_binds=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    else:
        engine = create_database_engine(settings)
        try:
            with engine.connect() as connection:
                context.configure(connection=connection, target_metadata=Base.metadata)
                with context.begin_transaction():
                    context.run_migrations()
        finally:
            engine.dispose()
