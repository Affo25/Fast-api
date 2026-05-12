from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class BranchProfile(BaseModel):
    branch_name: str
    code: str
    vp_name: str
    vp_title: str
    vp_contact: str
    vp_email: str
    street_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    status: Optional[str] = None
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
