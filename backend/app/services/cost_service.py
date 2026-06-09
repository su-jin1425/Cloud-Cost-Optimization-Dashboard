from typing import Dict, List
from sqlalchemy.orm import Session

from app.repositories.cloud_cost import cloud_cost_repo
from app.repositories.kubernetes import kubernetes_repo
from app.schemas.analytics import CloudCost, CostOverview


class CostService:
    """
    Service layer for cloud cost analytics.
    Computes aggregated metrics and delegates persistence operations to repositories.
    """

    def get_cost_overview(self, db: Session) -> CostOverview:
        """
        Assemble the unified cost overview across all providers.
        Computes MTD total, previous month total, MoM change, provider breakdown,
        and top services by spend.
        """
        total_mtd = cloud_cost_repo.get_mtd_total(db)
        total_prev = cloud_cost_repo.get_previous_month_total(db)

        if total_prev > 0:
            mom_change = round(((total_mtd - total_prev) / total_prev) * 100, 2)
        else:
            mom_change = 0.0

        return CostOverview(
            total_cost_mtd=total_mtd,
            total_cost_previous_month=total_prev,
            month_over_month_change_pct=mom_change,
            by_provider=cloud_cost_repo.get_total_by_provider(db),
            by_service=cloud_cost_repo.get_total_by_service(db),
        )

    def get_costs_by_provider(
        self, db: Session, provider: str, skip: int = 0, limit: int = 200
    ) -> List[CloudCost]:
        """Return paginated cloud costs filtered by cloud provider."""
        return cloud_cost_repo.get_by_provider(db, provider=provider, skip=skip, limit=limit)

    def get_kubernetes_costs(self, db: Session) -> Dict:
        """
        Return Kubernetes cost summary: clusters, namespace totals, and raw records.
        """
        clusters = kubernetes_repo.get_all_clusters(db)
        namespace_totals = kubernetes_repo.get_namespace_totals(db)
        records = kubernetes_repo.get_multi(db, skip=0, limit=500)

        return {
            "clusters": clusters,
            "namespace_totals": namespace_totals,
            "records": records,
        }


cost_service = CostService()
