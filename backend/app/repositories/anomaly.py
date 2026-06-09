from typing import List
from sqlalchemy.orm import Session

from app.repositories.base import RepositoryBase
from app.models.anomaly_events import AnomalyEvent
from app.schemas.analytics import AnomalyEvent as AnomalyEventSchema


class AnomalyRepository(RepositoryBase[AnomalyEvent, AnomalyEventSchema, AnomalyEventSchema]):

    def get_recent(self, db: Session, limit: int = 20) -> List[AnomalyEvent]:
        return (
            db.query(AnomalyEvent)
            .order_by(AnomalyEvent.detected_at.desc())
            .limit(limit)
            .all()
        )

    def get_by_account(self, db: Session, account_id: int) -> List[AnomalyEvent]:
        return (
            db.query(AnomalyEvent)
            .filter(AnomalyEvent.account_id == account_id)
            .order_by(AnomalyEvent.detected_at.desc())
            .all()
        )


anomaly_repo = AnomalyRepository(AnomalyEvent)
