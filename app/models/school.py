from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Literal, Optional


class School(BaseModel):
    name: str
    code: str
    email: str
    contact: str
    subdomain: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    logo: Optional[str] = None
    status: Literal["active", "inactive", "suspended"] = "active"
    admin_user_id: Optional[str] = None
    subscription_plan: str = "basic"
    subscription_status: Literal["active", "expired", "trial"] = "trial"
    subscription_start: Optional[datetime] = None
    subscription_end: Optional[datetime] = None
    max_students: int = 100
    max_staff: int = 20
    allowed_modules: List[str] = Field(default_factory=list)
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
