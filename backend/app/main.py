import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.router import api_router
from app.middleware.logging_middleware import RequestLoggingMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Platform starting up — API ready to serve requests")
    yield
    logger.info("Platform shutting down")


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    description=(
        "Enterprise Cloud Cost Optimization Dashboard API. "
        "Provides multi-cloud cost analytics, AI-driven optimization "
        "recommendations, Kubernetes cost visibility, and spend forecasting."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# --- Middleware ---
app.add_middleware(RequestLoggingMiddleware)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# --- Routers ---
app.include_router(api_router, prefix=settings.API_V1_STR)


# --- Top-level health check (no auth required, used by load balancers) ---
@app.get("/monitoring/health", tags=["Monitoring"])
def root_health_check():
    """Top-level health check endpoint for load balancer probes."""
    return {"status": "healthy", "version": "1.0.0"}
