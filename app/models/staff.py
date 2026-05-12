from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class Staff(BaseModel):
    code: str
    name: str
    father_name: str
    title: str
    staff_type: Optional[str] = None
    department_code: Optional[str] = None
    faculty_code: Optional[str] = None
    job_title: str
    identity_no: Optional[str] = None
    identity_type: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[str] = None
    religion: Optional[str] = None
    nationality: Optional[str] = None
    contact_no: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    status: Optional[str] = None
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
