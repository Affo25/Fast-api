from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class Department(BaseModel):
    name: str
    code: str
    status: str
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
