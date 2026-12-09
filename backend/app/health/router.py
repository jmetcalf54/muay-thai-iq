import logging
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import DatabaseNotConfiguredError, get_session
from app.health.schemas import HealthResponse, ReadinessResponse

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


def check_database(request: Request) -> bool:
    # Consume the same request-scoped lifecycle, catching acquisition failures too.
    try:
        with contextmanager(get_session)(request) as session:
            session.execute(text("SELECT 1"))
            return True
    except (DatabaseNotConfiguredError, SQLAlchemyError) as error:
        logger.warning("Database readiness failed: %s", type(error).__name__)
        return False


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Report process health without checking any external service."""
    return HealthResponse()


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse}},
)
def get_ready(
    response: Response, available: Annotated[bool, Depends(check_database)]
) -> ReadinessResponse:
    if not available:
        response.status_code = 503
    return ReadinessResponse(status="ready" if available else "unavailable")
