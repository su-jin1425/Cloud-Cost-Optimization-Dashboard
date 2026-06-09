from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.sql import func
from app.db.base_class import Base

class KubernetesCost(Base):
    __tablename__ = "kubernetes_costs"

    id = Column(Integer, primary_key=True, index=True)
    cluster_name = Column(String, index=True, nullable=False)
    namespace = Column(String, index=True, nullable=False)
    pod_name = Column(String, index=True)
    cpu_cost = Column(Float, nullable=False)
    memory_cost = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
