import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes import chat, health, metrics
from app.core.config import get_settings
from app.middleware.metrics_middleware import MetricsMiddleware
from app.middleware.request_logging_middleware import RequestLoggingMiddleware
settings = get_settings()

logger = logging.getLogger(__name__)
logger.info("Starting %s in %s environment", settings.app_name, settings.app_env)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup initiated")
    logger.info("Application name: %s", settings.app_name)
    logger.info("Environment: %s", settings.app_env)
    logger.info("Metrics enabled: %s", settings.enable_metrics)

    yield

    logger.info("Application shutdown initiated")
app = FastAPI(
    title=settings.app_name,
    description="Local-first personal AI agent with memory and RAG",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "status": "running",
        "app": settings.app_name,
        "environment": settings.app_env,
        "message": "Local agent server is alive."
    }

app.add_middleware(MetricsMiddleware)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(metrics.router)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(MetricsMiddleware)