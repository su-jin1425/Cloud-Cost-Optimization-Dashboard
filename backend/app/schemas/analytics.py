from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime


class CloudCostBase(BaseModel):
    service_name: str
    resource_type: Optional[str] = None
    cost_amount: float
    billing_date: datetime


class CloudCost(CloudCostBase):
    id: int
    account_id: int

    model_config = {"from_attributes": True}


class CostOverview(BaseModel):
    total_cost_mtd: float
    total_cost_previous_month: float
    month_over_month_change_pct: float
    by_provider: Dict[str, float]
    by_service: Dict[str, float]


class OptimizationRecommendationBase(BaseModel):
    recommendation_type: str
    estimated_savings: float
    recommendation_payload: Dict[str, Any]


class OptimizationRecommendation(OptimizationRecommendationBase):
    id: int
    account_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class AnomalyEvent(BaseModel):
    id: int
    account_id: int
    anomaly_type: str
    anomaly_score: float
    detected_at: datetime

    model_config = {"from_attributes": True}


class CostForecast(BaseModel):
    id: int
    account_id: int
    forecast_period: str
    predicted_cost: float
    confidence_score: float
    created_at: datetime

    model_config = {"from_attributes": True}


class KubernetesCost(BaseModel):
    id: int
    cluster_name: str
    namespace: str
    pod_name: Optional[str] = None
    cpu_cost: float
    memory_cost: float
    created_at: datetime

    model_config = {"from_attributes": True}
