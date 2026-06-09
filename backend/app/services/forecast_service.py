from typing import Dict, List
from sqlalchemy.orm import Session

from app.repositories.forecast import forecast_repo
from app.models.cost_forecasts import CostForecast


class ForecastService:
    """
    Service layer for cost forecasting analytics.
    Surfaces Prophet-generated predictions and budget summaries.
    """

    def get_monthly_forecasts(self, db: Session) -> List[CostForecast]:
        """Return all forecast records ordered by period ascending."""
        return forecast_repo.get_latest_monthly(db)

    def get_forecast_trends(self, db: Session) -> Dict:
        """
        Return forecast data formatted for chart rendering.
        Returns a dictionary with parallel lists of periods and predicted values.
        """
        records = forecast_repo.get_latest_monthly(db)
        periods = [r.forecast_period for r in records]
        values = [round(r.predicted_cost, 2) for r in records]
        confidence = [round(r.confidence_score, 4) for r in records]
        return {
            "periods": periods,
            "values": values,
            "confidence_scores": confidence,
        }

    def get_budget_summary(self, db: Session) -> Dict:
        """
        Return a high-level budget summary.
        Computes total forecasted spend and a budget utilization percentage
        assuming a default monthly budget cap of $50,000 for demonstration.
        """
        DEFAULT_MONTHLY_BUDGET = 50000.0
        records = forecast_repo.get_latest_monthly(db)
        if not records:
            return {
                "forecasted_total": 0.0,
                "budget_utilization_pct": 0.0,
                "budget_cap": DEFAULT_MONTHLY_BUDGET,
            }
        total = sum(r.predicted_cost for r in records[:30])
        utilization = round((total / DEFAULT_MONTHLY_BUDGET) * 100, 2)
        return {
            "forecasted_total": round(total, 2),
            "budget_utilization_pct": min(utilization, 100.0),
            "budget_cap": DEFAULT_MONTHLY_BUDGET,
        }


forecast_service = ForecastService()
