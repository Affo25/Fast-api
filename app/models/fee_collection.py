from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class FeeCollection(BaseModel):
    student_id: Optional[str] = None
    fee_head_code: Optional[str] = None
    amount: str
    deposit_date: str
    deposited_by: str
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
