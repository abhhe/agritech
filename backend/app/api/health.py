from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db

router = APIRouter(tags=["system"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "app": get_settings().APP_NAME,
        "database": "connected" if db_ok else "error",
    }


@router.get("/api/status")
def service_status(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "app": settings.APP_NAME,
        "database": "connected" if db_ok else "error",
        "gemini_ai_configured": bool(settings.GEMINI_API_KEY.strip()),
        "gemini_model": settings.GEMINI_MODEL,
        "weather_mode": settings.WEATHER_MODE,
        "market_mode": settings.MARKET_MODE,
        "agmarknet_configured": bool(settings.AGMARKNET_API_KEY.strip()),
        "voice_provider": settings.VOICE_PROVIDER,
    }
