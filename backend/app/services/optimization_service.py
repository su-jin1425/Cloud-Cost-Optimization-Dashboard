from typing import Dict, List
from sqlalchemy.orm import Session

from app.repositories.optimization import optimization_repo
from app.repositories.anomaly import anomaly_repo
from app.models.optimization_recommendations import OptimizationRecommendation
from app.models.anomaly_events import AnomalyEvent


class OptimizationService:
    """
    Service layer for cost optimization intelligence.
    Surfaces AI-driven recommendations and anomaly events.
    """

    def get_recommendations(
        self, db: Session, skip: int = 0, limit: int = 100
    ) -> List[OptimizationRecommendation]:
        """Return all cost optimization recommendations with pagination."""
        return optimization_repo.get_multi(db, skip=skip, limit=limit)

    def get_total_savings(self, db: Session) -> Dict[str, float]:
        """Return the aggregate estimated savings across all recommendations."""
        total = optimization_repo.get_total_savings(db)
        return {"total_estimated_savings": total}

    def get_anomalies(self, db: Session, limit: int = 50) -> List[AnomalyEvent]:
        """Return recent cost anomaly events, ordered by detection time descending."""
        return anomaly_repo.get_recent(db, limit=limit)


optimization_service = OptimizationService()
