from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class Customer(BaseModel):
    full_name: str
    email: str
    contact: Optional[str] = None
    password: str
    status: str = "active"
    access_rights: List[str] = Field(default_factory=list)
    last_login_time: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
