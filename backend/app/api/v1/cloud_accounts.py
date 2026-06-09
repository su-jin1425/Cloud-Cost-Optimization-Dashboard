from typing import Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, get_current_active_admin
from app.services.account_service import account_service
from app.schemas.cloud_account import CloudAccount, CloudAccountCreate
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[CloudAccount])
def list_accounts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Retrieve all registered cloud accounts.
    Available to all authenticated users.
    """
    return account_service.list_accounts(db, skip=skip, limit=limit)


@router.post("/", response_model=CloudAccount)
def create_account(
    *,
    db: Session = Depends(get_db),
    account_in: CloudAccountCreate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Register a new cloud provider account (AWS, Azure, or GCP).
    Returns HTTP 409 if the account identifier already exists.
    """
    return account_service.create_account(db, account_in=account_in)


@router.delete("/{account_id}", response_model=CloudAccount)
def delete_account(
    *,
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_admin),
) -> Any:
    """
    Delete a cloud account by ID. Restricted to Admin role.
    Returns HTTP 404 if the account does not exist.
    """
    return account_service.delete_account(db, account_id=account_id)
