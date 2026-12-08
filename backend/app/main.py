from fastapi import FastAPI

from app.core.config import Settings
from app.health.router import router as health_router


def create_app() -> FastAPI:
    """Validate configuration and assemble a new, independent API instance."""
    settings = Settings()
    app = FastAPI(title=settings.app_name)
    app.include_router(health_router, prefix="/api")
    return app
