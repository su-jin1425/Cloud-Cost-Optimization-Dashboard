from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.services.cost_service import cost_service
from app.schemas.analytics import CloudCost, CostOverview, KubernetesCost
from app.models.user import User

router = APIRouter()


@router.get("/overview", response_model=CostOverview)
def get_cost_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Return a unified cost overview across all connected cloud providers.
    Includes month-to-date total, previous month total, MoM change percentage,
    per-provider breakdown, and top services by spend.
    """
    return cost_service.get_cost_overview(db)


@router.get("/aws", response_model=List[CloudCost])
def get_aws_costs(
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Return paginated cost records for AWS accounts."""
    return cost_service.get_costs_by_provider(db, provider="aws", skip=skip, limit=limit)


@router.get("/azure", response_model=List[CloudCost])
def get_azure_costs(
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Return paginated cost records for Azure accounts."""
    return cost_service.get_costs_by_provider(db, provider="azure", skip=skip, limit=limit)


@router.get("/gcp", response_model=List[CloudCost])
def get_gcp_costs(
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """Return paginated cost records for GCP accounts."""
    return cost_service.get_costs_by_provider(db, provider="gcp", skip=skip, limit=limit)


@router.get("/kubernetes")
def get_kubernetes_costs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Return Kubernetes cost breakdown including cluster list,
    namespace-level cost aggregations, and individual pod-level records.
    """
    return cost_service.get_kubernetes_costs(db)
