from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_provider, get_settings
from app.core.config import Settings
from app.services.llm.base import LLMProvider

router = APIRouter(tags=["health"])


@router.get("/")
def root() -> dict[str, str]:
    return {"message": "SourceMind AI API is running"}


@router.get("/health")
def health(
    settings: Settings = Depends(get_settings),
    provider: LLMProvider = Depends(get_provider),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    database_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        database_status = "disconnected"

    return {
        "status": "ok",
        "database": database_status,
        "llm_provider": provider.provider_name,
        "environment": settings.environment,
    }
