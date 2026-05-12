from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class Account(BaseModel):
    accountName: str
    accountType: str
    openingBalance: str
    accountHeadId: Optional[str] = None
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
