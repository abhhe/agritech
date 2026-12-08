from contextlib import asynccontextmanager
import logging
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import (
    admin,
    assistant,
    auth,
    buyers,
    diagnosis,
    farmer,
    health,
    knowledge,
    markets,
    orders,
    recommendations,
    schemes,
    weather,
)
from app.core.config import get_settings
from app.core.security import check_rate_limit
from app.database.session import init_db

settings = get_settings()


logger = logging.getLogger("kisan_saathi.startup")


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.ENVIRONMENT.lower() == "production" and settings.SECRET_KEY == "dev-only-change-in-production":
        raise RuntimeError("SECRET_KEY must be changed from the development default in production.")
    logger.info(
        "Startup config: env=%s gemini_configured=%s gemini_model=%s weather_mode=%s market_mode=%s agmarknet_configured=%s voice_provider=%s",
        settings.ENVIRONMENT,
        bool(settings.GEMINI_API_KEY.strip()),
        settings.GEMINI_MODEL,
        settings.WEATHER_MODE,
        settings.MARKET_MODE,
        bool(settings.AGMARKNET_API_KEY.strip()),
        settings.VOICE_PROVIDER,
    )
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(check_rate_limit)],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {type(exc).__name__}"},
    )


app.include_router(health.router)
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(farmer.router, prefix=settings.API_PREFIX)
app.include_router(assistant.router, prefix=settings.API_PREFIX)
app.include_router(diagnosis.router, prefix=settings.API_PREFIX)
app.include_router(recommendations.router, prefix=settings.API_PREFIX)
app.include_router(weather.router, prefix=settings.API_PREFIX)
app.include_router(markets.router, prefix=settings.API_PREFIX)
app.include_router(buyers.router, prefix=settings.API_PREFIX)
app.include_router(orders.router, prefix=settings.API_PREFIX)
app.include_router(admin.router, prefix=settings.API_PREFIX)
app.include_router(schemes.router, prefix=settings.API_PREFIX)
app.include_router(knowledge.router, prefix=settings.API_PREFIX)
