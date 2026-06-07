from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.dependencies import build_services
from app.api.routes import analytics, auth, interactions, monitoring, recommendations
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.middleware.rate_limit import InMemoryRateLimitMiddleware


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(
        title=settings.app_name,
        version="2.0.0",
        description="Hybrid recommendation engine with collaborative filtering and vector retrieval.",
    )
    app.state.services = build_services()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(InMemoryRateLimitMiddleware, limit_per_minute=settings.rate_limit_per_minute)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(recommendations.router, prefix=settings.api_prefix)
    app.include_router(interactions.router, prefix=settings.api_prefix)
    app.include_router(analytics.router, prefix=settings.api_prefix)
    app.include_router(monitoring.router, prefix=settings.api_prefix)
    return app


app = create_app()

