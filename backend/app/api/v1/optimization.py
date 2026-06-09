from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.services.optimization_service import optimization_service
from app.schemas.analytics import AnomalyEvent, OptimizationRecommendation
from app.models.user import User

router = APIRouter()


@router.get("/recommendations", response_model=List[OptimizationRecommendation])
def get_recommendations(
    skip: int = 0,
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Return AI-generated cost optimization recommendations.
    Includes idle resource detections, rightsizing suggestions,
    and reserved instance opportunities.
    """
    return optimization_service.get_recommendations(db, skip=skip, limit=limit)


@router.get("/savings")
def get_total_savings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Return the aggregate estimated monthly savings across all active recommendations.
    """
    return optimization_service.get_total_savings(db)


@router.get("/anomalies", response_model=List[AnomalyEvent])
def get_anomalies(
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Return recent cost anomaly events detected by the Isolation Forest model.
    Results are ordered by detection time, most recent first.
    """
    return optimization_service.get_anomalies(db, limit=limit)
