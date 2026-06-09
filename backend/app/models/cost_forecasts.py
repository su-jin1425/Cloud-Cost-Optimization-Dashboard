from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from app.db.base_class import Base

class CostForecast(Base):
    __tablename__ = "cost_forecasts"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("cloud_accounts.id"), index=True)
    forecast_period = Column(String, index=True) # e.g. "2026-07"
    predicted_cost = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
