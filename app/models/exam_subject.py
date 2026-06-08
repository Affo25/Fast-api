from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal, Optional


class ExamSubject(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    status: Literal["active", "inactive"] = "active"
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
