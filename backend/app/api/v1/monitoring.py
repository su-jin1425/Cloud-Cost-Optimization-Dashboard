from fastapi import APIRouter, Response
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import text

from app.db.session import SessionLocal

router = APIRouter()


@router.get("/health")
def health_check():
    """
    Platform health check endpoint.
    Verifies the API process is alive and attempts a lightweight
    database connectivity check by opening and immediately closing a session.
    """
    db_status = "healthy"
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
    except Exception:
        db_status = "unreachable"

    return {
        "status": "healthy",
        "version": "1.0.0",
        "db_status": db_status,
    }


@router.get("/metrics", response_class=PlainTextResponse)
def metrics():
    """
    Expose Prometheus metrics in the standard text-based exposition format.
    Scraped by Prometheus on the configured interval.
    """
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
