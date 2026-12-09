from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.db.session import create_database_engine
from app.health.router import router as health_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Validate configuration and assemble a new, independent API instance."""
    settings = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = (
            create_database_engine(settings)
            if settings.database_url is not None
            else None
        )
        app.state.session_factory = sessionmaker(engine) if engine is not None else None
        try:
            yield
        finally:
            if engine is not None:
                engine.dispose()
            app.state.session_factory = None

    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.include_router(health_router, prefix="/api")
    return app
