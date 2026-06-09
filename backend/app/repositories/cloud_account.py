from typing import List, Optional
from sqlalchemy.orm import Session

from app.repositories.base import RepositoryBase
from app.models.cloud_accounts import CloudAccount
from app.schemas.cloud_account import CloudAccountCreate


class CloudAccountRepository(RepositoryBase[CloudAccount, CloudAccountCreate, CloudAccountCreate]):

    def get_by_identifier(self, db: Session, identifier: str) -> Optional[CloudAccount]:
        return db.query(CloudAccount).filter(
            CloudAccount.account_identifier == identifier
        ).first()

    def get_by_provider(self, db: Session, provider: str) -> List[CloudAccount]:
        return db.query(CloudAccount).filter(
            CloudAccount.provider == provider
        ).all()


cloud_account_repo = CloudAccountRepository(CloudAccount)
