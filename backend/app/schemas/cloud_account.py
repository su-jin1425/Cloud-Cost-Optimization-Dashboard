from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class CloudAccountBase(BaseModel):
    provider: str
    account_name: str
    account_identifier: str


class CloudAccountCreate(CloudAccountBase):
    pass


class CloudAccount(CloudAccountBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
