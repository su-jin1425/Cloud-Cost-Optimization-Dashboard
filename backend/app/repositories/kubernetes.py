from typing import Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.repositories.base import RepositoryBase
from app.models.kubernetes_costs import KubernetesCost
from app.schemas.analytics import KubernetesCost as KubernetesCostSchema


class KubernetesRepository(RepositoryBase[KubernetesCost, KubernetesCostSchema, KubernetesCostSchema]):

    def get_by_cluster(self, db: Session, cluster_name: str) -> List[KubernetesCost]:
        return (
            db.query(KubernetesCost)
            .filter(KubernetesCost.cluster_name == cluster_name)
            .all()
        )

    def get_namespace_totals(self, db: Session) -> Dict[str, float]:
        rows = (
            db.query(
                KubernetesCost.namespace,
                func.sum(KubernetesCost.cpu_cost + KubernetesCost.memory_cost),
            )
            .group_by(KubernetesCost.namespace)
            .order_by(func.sum(KubernetesCost.cpu_cost + KubernetesCost.memory_cost).desc())
            .all()
        )
        return {row[0]: round(row[1] or 0.0, 2) for row in rows}

    def get_all_clusters(self, db: Session) -> List[str]:
        rows = db.query(KubernetesCost.cluster_name).distinct().all()
        return [r[0] for r in rows]


kubernetes_repo = KubernetesRepository(KubernetesCost)
