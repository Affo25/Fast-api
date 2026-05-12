from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class ClassAttendance(BaseModel):
    student_id: str
    class_code: str
    date: str
    status: Literal["present", "absent", "onLeave"]
    branch_id: Optional[str] = None
    client_id: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
