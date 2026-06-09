from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.repositories.base import RepositoryBase
from app.models.cloud_costs import CloudCost
from app.models.cloud_accounts import CloudAccount
from app.schemas.analytics import CloudCostBase


class CloudCostRepository(RepositoryBase[CloudCost, CloudCostBase, CloudCostBase]):

    def get_by_provider(
        self,
        db: Session,
        provider: str,
        skip: int = 0,
        limit: int = 200,
    ) -> List[CloudCost]:
        return (
            db.query(CloudCost)
            .join(CloudAccount, CloudCost.account_id == CloudAccount.id)
            .filter(CloudAccount.provider == provider)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_mtd_total(self, db: Session) -> float:
        now = datetime.utcnow()
        start_of_month = datetime(now.year, now.month, 1)
        result = (
            db.query(func.sum(CloudCost.cost_amount))
            .filter(CloudCost.billing_date >= start_of_month)
            .scalar()
        )
        return round(result or 0.0, 2)

    def get_total_by_provider(self, db: Session) -> dict:
        now = datetime.utcnow()
        start_of_month = datetime(now.year, now.month, 1)
        rows = (
            db.query(CloudAccount.provider, func.sum(CloudCost.cost_amount))
            .join(CloudCost, CloudAccount.id == CloudCost.account_id)
            .filter(CloudCost.billing_date >= start_of_month)
            .group_by(CloudAccount.provider)
            .all()
        )
        return {row[0]: round(row[1] or 0.0, 2) for row in rows}

    def get_total_by_service(self, db: Session) -> dict:
        now = datetime.utcnow()
        start_of_month = datetime(now.year, now.month, 1)
        rows = (
            db.query(CloudCost.service_name, func.sum(CloudCost.cost_amount))
            .filter(CloudCost.billing_date >= start_of_month)
            .group_by(CloudCost.service_name)
            .order_by(func.sum(CloudCost.cost_amount).desc())
            .limit(10)
            .all()
        )
        return {row[0]: round(row[1] or 0.0, 2) for row in rows}

    def get_previous_month_total(self, db: Session) -> float:
        now = datetime.utcnow()
        start_of_this_month = datetime(now.year, now.month, 1)
        if now.month == 1:
            start_of_prev_month = datetime(now.year - 1, 12, 1)
        else:
            start_of_prev_month = datetime(now.year, now.month - 1, 1)

        result = (
            db.query(func.sum(CloudCost.cost_amount))
            .filter(
                CloudCost.billing_date >= start_of_prev_month,
                CloudCost.billing_date < start_of_this_month,
            )
            .scalar()
        )
        return round(result or 0.0, 2)


cloud_cost_repo = CloudCostRepository(CloudCost)
