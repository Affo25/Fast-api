from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class FeeStructure(BaseModel):
    class_list_id: Optional[str] = None
    fee_type_code: Optional[str] = None
    account_id: Optional[str] = None
    fee_amount: Optional[str] = None
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
