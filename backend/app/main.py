"""
AI-Powered Cotton & Groundnut Market Linkage Platform
FastAPI application entry point.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1 import (
    admin,
    auth,
    buyers,
    chatbot,
    farmers,
    income,
    listings,
    matching,
    notifications,
    prices,
    quality,
    storage,
)
from app.config.settings import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)

# ── Rate limiter ──────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s [env=%s]", settings.APP_NAME, settings.APP_VERSION, settings.APP_ENV)
    if settings.DEMO_MODE:
        logger.warning("DEMO MODE is enabled. All market data is simulated.")

    # ── LLM provider startup validation ──────────────────────
    from app.services.llm.provider import get_llm_provider
    llm = get_llm_provider()
    if llm.available:
        logger.info("AI assistant: %s provider active (model=%s).",
                    llm.provider_name.upper(),
                    getattr(llm, "_model", "unknown"))
    else:
        logger.warning(
            "AI assistant: no LLM provider configured (%s). "
            "Chatbot will use rule-based responses. "
            "Set GROQ_API_KEY or IBM_WATSONX_APIKEY to enable AI responses.",
            llm.provider_name,
        )

    yield
    logger.info("Application shutdown.")


# ── App factory ───────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-Powered Cotton & Groundnut Market Linkage Platform for Gujarat farmers. "
        "Provides Agentic AI market intelligence, buyer matching, quality grading, and income analytics."
    ),
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# ── Middleware ────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Global error handler ──────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception: %s", exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again later."},
    )

# ── Routers ───────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth.router,           prefix=API_PREFIX)
app.include_router(farmers.router,        prefix=API_PREFIX)
app.include_router(buyers.router,         prefix=API_PREFIX)
app.include_router(prices.router,         prefix=API_PREFIX)
app.include_router(listings.router,       prefix=API_PREFIX)
app.include_router(matching.router,       prefix=API_PREFIX)
app.include_router(storage.router,        prefix=API_PREFIX)
app.include_router(quality.router,        prefix=API_PREFIX)
app.include_router(income.router,         prefix=API_PREFIX)
app.include_router(chatbot.router,        prefix=API_PREFIX)
app.include_router(notifications.router,  prefix=API_PREFIX)
app.include_router(admin.router,          prefix=API_PREFIX)


# ── Health check ──────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "env": settings.APP_ENV,
        "demo_mode": settings.DEMO_MODE,
    }
