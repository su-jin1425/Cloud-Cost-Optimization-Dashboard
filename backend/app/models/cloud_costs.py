from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from app.db.base_class import Base

class CloudCost(Base):
    __tablename__ = "cloud_costs"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("cloud_accounts.id"), index=True)
    service_name = Column(String, index=True)
    resource_type = Column(String)
    cost_amount = Column(Float, nullable=False)
    billing_date = Column(DateTime(timezone=True), index=True, nullable=False)
