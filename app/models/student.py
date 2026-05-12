from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class Student(BaseModel):
    name: str
    father_name: str
    father_cnic: str
    reg_no: str
    roll_no: str
    class_code: str
    identity_no: Optional[str] = None
    identity_type: Optional[str] = None
    reg_date: Optional[datetime] = None
    admission_form_no: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[datetime] = None
    contact_no: Optional[str] = None
    email: Optional[str] = None
    street_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    birth_place: Optional[str] = None
    religion: Optional[str] = None
    nationality: Optional[str] = None
    blood_group: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_no: Optional[str] = None
    photo: Optional[str] = None
    guardian_ids: List[str] = Field(default_factory=list)
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
