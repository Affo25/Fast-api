from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class Guardian(BaseModel):
    guardian_code: str
    name: str
    father_name: str
    father_cnic: str
    identity_type: Optional[str] = None
    identity_no: str
    contact_no: str
    email: str
    street_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
