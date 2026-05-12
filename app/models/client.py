from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class Client(BaseModel):
    name: str
    code: str
    email: str
    contact: str
    status: Literal["active", "inactive"] = "active"
    package_name: Optional[str] = None
    company_name: Optional[str] = None
    address: Optional[str] = None
    country: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
