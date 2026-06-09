from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.repositories.base import RepositoryBase
from app.models.optimization_recommendations import OptimizationRecommendation
from app.schemas.analytics import OptimizationRecommendationBase


class OptimizationRepository(RepositoryBase[OptimizationRecommendation, OptimizationRecommendationBase, OptimizationRecommendationBase]):

    def get_by_account(
        self, db: Session, account_id: int, skip: int = 0, limit: int = 100
    ) -> List[OptimizationRecommendation]:
        return (
            db.query(OptimizationRecommendation)
            .filter(OptimizationRecommendation.account_id == account_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_total_savings(self, db: Session) -> float:
        result = db.query(
            func.sum(OptimizationRecommendation.estimated_savings)
        ).scalar()
        return round(result or 0.0, 2)


optimization_repo = OptimizationRepository(OptimizationRecommendation)
