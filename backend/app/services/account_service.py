from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.cloud_account import cloud_account_repo
from app.models.cloud_accounts import CloudAccount
from app.schemas.cloud_account import CloudAccountCreate


class AccountService:
    """
    Service layer for cloud account management.
    Enforces business rules such as uniqueness of account identifiers.
    """

    def create_account(self, db: Session, account_in: CloudAccountCreate) -> CloudAccount:
        """
        Create a new cloud account after validating no duplicate identifier exists.
        Raises HTTP 409 if an account with the same identifier already exists.
        """
        existing = cloud_account_repo.get_by_identifier(
            db, identifier=account_in.account_identifier
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"An account with identifier '{account_in.account_identifier}' already exists.",
            )
        return cloud_account_repo.create(db, obj_in=account_in)

    def list_accounts(
        self, db: Session, skip: int = 0, limit: int = 100
    ) -> List[CloudAccount]:
        """Return all registered cloud accounts with pagination."""
        return cloud_account_repo.get_multi(db, skip=skip, limit=limit)

    def delete_account(self, db: Session, account_id: int) -> CloudAccount:
        """
        Remove a cloud account by ID.
        Raises HTTP 404 if account does not exist.
        """
        account = cloud_account_repo.get(db, id=account_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cloud account with id {account_id} not found.",
            )
        return cloud_account_repo.remove(db, id=account_id)


account_service = AccountService()
