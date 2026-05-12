from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class Transaction(BaseModel):
    transaction_date: str
    description: str
    debit: str
    credit: str
    account_id: Optional[str] = None
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
