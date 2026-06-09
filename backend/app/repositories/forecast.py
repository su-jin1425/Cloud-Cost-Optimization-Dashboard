from typing import List
from sqlalchemy.orm import Session

from app.repositories.base import RepositoryBase
from app.models.cost_forecasts import CostForecast
from app.schemas.analytics import CostForecast as CostForecastSchema


class ForecastRepository(RepositoryBase[CostForecast, CostForecastSchema, CostForecastSchema]):

    def get_by_account(self, db: Session, account_id: int) -> List[CostForecast]:
        return (
            db.query(CostForecast)
            .filter(CostForecast.account_id == account_id)
            .order_by(CostForecast.forecast_period.asc())
            .all()
        )

    def get_latest_monthly(self, db: Session) -> List[CostForecast]:
        return (
            db.query(CostForecast)
            .order_by(CostForecast.forecast_period.asc())
            .limit(90)
            .all()
        )


forecast_repo = ForecastRepository(CostForecast)
