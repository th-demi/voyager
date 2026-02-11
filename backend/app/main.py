from contextlib import asynccontextmanager

import sentry_sdk
from fastapi import FastAPI
from prometheus_client import make_asgi_app

from app.api import api_router
from app.core.config import settings
from app.core.database import close_db, init_db
from app.core.exceptions import setup_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.middleware import setup_middleware
from app.mcp.client import mcp_client

logger = get_logger(__name__)


def init_sentry():
    """Initialize Sentry for error tracking"""
    if settings.SENTRY_DSN and settings.is_production:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            traces_sample_rate=0.1,
            profiles_sample_rate=0.1,
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    await init_db()
    await mcp_client.initialize()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await mcp_client.close()
    await close_db()
    logger.info("Shutdown complete")


def create_application() -> FastAPI:
    """Application factory"""
    configure_logging()
    init_sentry()
    
    app = FastAPI(
        title=settings.APP_NAME,
        description="Hyper-Personalized Trip Planner with Real-Time Adaptation",
        version=settings.APP_VERSION,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan
    )
    
    # Setup middleware
    setup_middleware(app)
    
    # Setup exception handlers
    setup_exception_handlers(app)
    
    # Metrics endpoint
    if settings.ENABLE_METRICS:
        metrics_app = make_asgi_app()
        app.mount("/metrics", metrics_app)
    
    # API routes
    app.include_router(api_router, prefix="/api")
    
    # Health check
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT
        }
    
    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development
    )