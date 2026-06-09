from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from app.db.base_class import Base

class AnomalyEvent(Base):
    __tablename__ = "anomaly_events"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("cloud_accounts.id"), index=True)
    anomaly_type = Column(String, index=True)
    anomaly_score = Column(Float, nullable=False)
    detected_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
